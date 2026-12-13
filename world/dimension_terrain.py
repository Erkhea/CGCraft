import world.terrain as terrain
from core.noise import hash16, noise1
from core.dimensions import OVERWORLD, NETHER, END
from core.blocks import AIR, BEDROCK, LAVA, NETHERRACK, GLOWSTONE
from core.blocks import QUARTZ_ORE, END_STONE, OBSIDIAN

NETHER_BIOME = 4
END_BIOME = 5


def _end_surface(x):
    center = ((x + 64) // 128) * 128
    distance = abs(x - center)
    if distance > 24:
        return 0
    height = 55 - distance // 3 + noise1(x, 8, 710) // 32
    return max(40, min(61, height))


def info(dimension, x):
    if dimension == OVERWORLD:
        return terrain.info(x)
    if dimension == NETHER:
        return (30 + noise1(x, 20, 901) // 10, NETHER_BIOME)
    return _end_surface(x), END_BIOME


def chunk(dimension, cx):
    if dimension == OVERWORLD:
        return terrain.chunk(cx)
    x0 = cx * terrain.CH
    columns = []
    if dimension == NETHER:
        for i in range(terrain.CH):
            x = x0 + i
            surface = info(dimension, x)[0]
            col = [AIR] * terrain.WORLD_H
            for y in range(1, surface):
                col[y] = NETHERRACK
            col[0] = BEDROCK
            col[terrain.WORLD_H - 1] = BEDROCK
            if hash16(x // 5, 930) % 13 == 0:
                vein_y = 8 + hash16(x, 932) % max(1, surface - 9)
                col[vein_y] = QUARTZ_ORE
                if vein_y + 1 < surface and hash16(x, 933) & 1:
                    col[vein_y + 1] = QUARTZ_ORE
            columns.append(col)
        if hash16(cx, 940) % 5 == 0:
            x = hash16(cx, 941) % terrain.CH
            y = 68 + hash16(cx, 942) % 18
            columns[x][y] = GLOWSTONE
            if x + 1 < terrain.CH:
                columns[x + 1][y] = GLOWSTONE
    else:
        for i in range(terrain.CH):
            x = x0 + i
            surface = _end_surface(x)
            col = [AIR] * terrain.WORLD_H
            if surface:
                for y in range(max(1, surface - 9), surface):
                    col[y] = END_STONE
                if abs(x) in (12, 13):
                    for y in range(surface, min(surface + 10,
                                                terrain.WORLD_H - 1)):
                        col[y] = OBSIDIAN
            columns.append(col)
    return columns
