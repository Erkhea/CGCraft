# Cave networks made of "worms": main tunnels, side branches and caverns.
# Every chunk simulates the worms of all source chunks within RANGE chunks
# and keeps only the cells that fall inside itself, so caves continue across
# chunk (and section) borders and never depend on load order.
# Positions are in 1/16 block units; a block centre is wx*16 + 8.
from core.blocks import WATER, BEDROCK
from core.noise import Rng, noise2

CH = 16
RANGE = 3                      # source chunks looked at on each side
STEP_C = (24, 24, 22, 20, 17, 13)      # horizontal step per pitch 0..5
STEP_S = (0, 5, 9, 13, 17, 20)         # vertical step per pitch 0..5


def _blob(ctx, px, py, r):
    # Round-ish tunnel cross section with a noisy (ragged) wall.
    cols = ctx[0]
    ymax = ctx[1]
    x0 = ctx[2]
    bx0 = (px - r) // 16
    bx1 = (px + r) // 16
    if bx1 < x0 or bx0 >= x0 + CH:
        return
    by0 = (py - r) // 16
    by1 = (py + r) // 16
    if by0 < 1:
        by0 = 1
    if bx0 < x0:
        bx0 = x0
    if bx1 > x0 + CH - 1:
        bx1 = x0 + CH - 1
    for wx in range(bx0, bx1 + 1):
        i = wx - x0
        c = cols[i]
        top = ymax[i]
        if by1 < top:
            top = by1
        dx = wx * 16 + 8 - px
        for wy in range(by0, top + 1):
            dy = wy * 16 + 8 - py
            f = 80 + noise2(wx, wy, 10, 8, 23) * 40 // 255     # 80..120 %
            rr = r * f // 100
            if dx * dx + dy * dy < rr * rr:
                if c[wy] != WATER and c[wy] != BEDROCK:
                    c[wy] = 0


def _ellipse(ctx, px, py, rx, ry):
    # Cavern chamber part: an ellipse with a noisy wall.
    cols = ctx[0]
    ymax = ctx[1]
    x0 = ctx[2]
    bx0 = (px - rx) // 16
    bx1 = (px + rx) // 16
    if bx1 < x0 or bx0 >= x0 + CH:
        return
    by0 = (py - ry) // 16
    by1 = (py + ry) // 16
    if by0 < 1:
        by0 = 1
    if bx0 < x0:
        bx0 = x0
    if bx1 > x0 + CH - 1:
        bx1 = x0 + CH - 1
    for wx in range(bx0, bx1 + 1):
        i = wx - x0
        c = cols[i]
        top = ymax[i]
        if by1 < top:
            top = by1
        u = (wx * 16 + 8 - px) * 128 // rx
        for wy in range(by0, top + 1):
            v = (wy * 16 + 8 - py) * 128 // ry
            f = 85 + noise2(wx, wy, 10, 8, 27) * 30 // 255     # 85..115 %
            if u * u + v * v < 16384 * f * f // 10000:
                if c[wy] != WATER and c[wy] != BEDROCK:
                    c[wy] = 0


def _worm(ctx, rng, px, py, hdir, pitch, length, r, rmin, rmax, main):
    lo = ctx[3]
    hi = ctx[4]
    for i in range(length):
        roll = rng.below(10)
        if roll < 2:
            pitch += 1
        elif roll < 4:
            pitch -= 1
        if pitch > 2 and rng.below(3) == 0:
            pitch -= 1
        elif pitch < -2 and rng.below(3) == 0:
            pitch += 1
        if pitch > 4:
            pitch = 4
        elif pitch < -4:
            pitch = -4
        wr = rng.below(6)
        if wr == 0 and r < rmax:
            r += 2
        elif wr == 1 and r > rmin:
            r -= 2
        k = pitch
        if k < 0:
            k = -k
        px += hdir * STEP_C[k]
        if pitch >= 0:
            py += STEP_S[k]
        else:
            py -= STEP_S[k]
        if py < 72:                  # keep tunnels off the bedrock layer
            py = 72
            pitch = 1
        elif py > 1100:
            py = 1100
            pitch = -1
        if px < lo or px > hi:       # stay inside the area chunks look at
            break
        _blob(ctx, px, py, r)
        if main:
            yb = py // 16
            pb = 2
            if yb < 40:
                pb += 3
            if yb < 24:
                pb += 3
            if rng.below(100) < pb:          # side branch, own random stream
                cr = Rng(rng.next(), rng.next(), 77)
                d = -1
                if cr.below(2):
                    d = 1
                _worm(ctx, cr, px, py, d, cr.below(5) - 2,
                      8 + cr.below(12), 18, 14, 24, False)


def _tunnel(ctx, rng, px, py):
    hdir = -1
    if rng.below(2):
        hdir = 1
    yb = py // 16
    r = 20 + rng.below(8)
    rmax = 34
    if yb < 40:
        r += 5
        rmax = 40
    if yb < 24:
        r += 5
        rmax = 46
    _worm(ctx, rng, px, py, hdir, rng.below(5) - 2, 30 + rng.below(30),
          r, 11, rmax, True)


def _cavern(ctx, rng, cxp, cyp, pools):
    # 3-6 overlapping noisy ellipses; deep ones may hold a lava pool.
    px = cxp * 16 + 8
    py = cyp * 16 + 8
    minx = px
    maxx = px
    for k in range(3 + rng.below(4)):
        rx = 44 + rng.below(70)
        ry = 28 + rng.below(36)
        _ellipse(ctx, px, py, rx, ry)
        if px - rx < minx:
            minx = px - rx
        if px + rx > maxx:
            maxx = px + rx
        px += rng.below(97) - 48
        py += rng.below(49) - 24
    if cyp < 34 and rng.below(100) < 55:
        pools.append((minx // 16, maxx // 16, cyp - 1))
    if rng.below(100) < 60:
        _tunnel(ctx, rng, px, py)


def _source(ctx, s, pools):
    rng = Rng(s, 0, 41)
    for k in range(2):                       # caverns: more common deep down
        cyp = 8 + rng.below(46)
        chance = 24
        if cyp >= 46:
            chance = 4
        elif cyp >= 32:
            chance = 11
        roll = rng.below(100)
        cxp = s * CH + rng.below(CH)
        if roll < chance:
            _cavern(ctx, rng, cxp, cyp, pools)
    if rng.below(100) < 55:                  # one main tunnel
        y = 8 + rng.below(24) + rng.below(24)
        x = s * CH * 16 + rng.below(CH * 16)
        _tunnel(ctx, rng, x, y * 16 + 8)


def carve(cols, ymax, cx):
    # Carve caves into the 16 columns of chunk cx. ymax[i] is the highest
    # row that may be removed in column i. Returns lava pool descriptions
    # (first column, last column, level) in absolute coordinates.
    pools = []
    for s in range(cx - RANGE, cx + RANGE + 1):
        a = s * CH
        ctx = (cols, ymax, cx * CH, (a - 48) * 16, (a + 64) * 16)
        _source(ctx, s, pools)
    return pools
