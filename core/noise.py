# Integer-only hash, value noise and a tiny random stream. Everything is
# deterministic for a given SEED and keeps every product under 2**30.
from random import *
SEED = randint(0,9999)

_PT_CACHE_LIMIT = 256
_pt_gx = [None] * _PT_CACHE_LIMIT
_pt_gy = [None] * _PT_CACHE_LIMIT
_pt_salt = [None] * _PT_CACHE_LIMIT
_pt_value = [0] * _PT_CACHE_LIMIT
_pt_count = 0
_cache_stats = {"hits": 0, "misses": 0, "clears": 0, "evictions": 0}


def reset_cache():
    global _pt_count
    for i in range(_PT_CACHE_LIMIT):
        _pt_gx[i] = None
        _pt_gy[i] = None
        _pt_salt[i] = None
        _pt_value[i] = 0
    _pt_count = 0
    _cache_stats["clears"] += 1


def set_seed(seed):
    global SEED
    SEED = seed
    reset_cache()
    _cache_stats["hits"] = 0
    _cache_stats["misses"] = 0
    _cache_stats["evictions"] = 0


def cache_stats():
    hits = _cache_stats["hits"]
    misses = _cache_stats["misses"]
    total = hits + misses
    return (hits, misses,
            hits * 100 // total if total else 0,
            _pt_count, _cache_stats["clears"])


def reset_cache_stats():
    _cache_stats["hits"] = 0
    _cache_stats["misses"] = 0
    _cache_stats["clears"] = 0
    _cache_stats["evictions"] = 0


def hash16(n, salt):
    n = ((n & 0xFFFF) * 1619 + salt * 31337 + SEED * 6971) & 0xFFFF
    n = (n * 1103 + 12345) & 0xFFFF
    n ^= n >> 5
    n = (n * 1103 + 6789) & 0xFFFF
    n ^= n >> 7
    return n


def _pt(gx, gy, salt):
    global _pt_count
    slot = (gx * 131 + gy * 7919 + salt * 31337) % _PT_CACHE_LIMIT
    if (_pt_gx[slot] is not None
            and _pt_gx[slot] == gx
            and _pt_gy[slot] == gy
            and _pt_salt[slot] == salt):
        _cache_stats["hits"] += 1
        return _pt_value[slot]
    if _pt_gx[slot] is None:
        _pt_count += 1
    else:
        _cache_stats["evictions"] += 1
    value = hash16(gx * 131 + gy * 7919, salt) >> 8  # 0..255
    _pt_gx[slot] = gx
    _pt_gy[slot] = gy
    _pt_salt[slot] = salt
    _pt_value[slot] = value
    _cache_stats["misses"] += 1
    return value


def noise1(x, size, salt):
    # Smooth 1-D noise 0..255, a new random value every `size` columns.
    gx = x // size
    a = _pt(gx, 0, salt)
    b = _pt(gx + 1, 0, salt)
    return a + (b - a) * (x - gx * size) // size


def noise1_domain(x, size, salt, domain):
    # A separate lattice row lets independent fields share one scale.
    gx = x // size
    a = _pt(gx, domain, salt)
    b = _pt(gx + 1, domain, salt)
    return a + (b - a) * (x - gx * size) // size


def noise2(x, y, sx, sy, salt):
    # Smooth 2-D noise 0..255 on a grid of sx by sy blocks.
    gx = x // sx
    gy = y // sy
    fx = x - gx * sx
    fy = y - gy * sy
    a = _pt(gx, gy, salt)
    b = _pt(gx + 1, gy, salt)
    c = _pt(gx, gy + 1, salt)
    d = _pt(gx + 1, gy + 1, salt)
    top = a + (b - a) * fx // sx
    bot = c + (d - c) * fx // sx
    return top + (bot - top) * fy // sy


class Rng:
    # Two independent 16-bit LCGs combined (32 bits of state, so different
    # seeds essentially never produce shifted copies of one another).
    # The same (a, b, salt) always gives the same stream.
    def __init__(self, a, b, salt):
        self.s1 = hash16(a * 131 + b * 7919 + 17, salt)
        self.s2 = hash16(a * 977 + b * 31 + 5, salt + 99)
        for i in range(3):
            self.next()

    def next(self):
        self.s1 = (self.s1 * 12345 + 6789) & 0xFFFF
        self.s2 = (self.s2 * 4869 + 13849) & 0xFFFF
        return ((self.s1 >> 4) ^ (self.s2 >> 3)) & 0xFFF      # 0..4095

    def below(self, n):
        return self.next() % n
