import world.terrain as terrain
from core.noise import hash16
from core.blocks import AIR, CHEST, FARMLAND, WATER, OAK_LOG, OAK_PLANKS, DIRT
from core.blocks import SEEDS, WHEAT_ITEM, STICK, COAL_ITEM

REGION_COLUMNS = terrain.CH * 12


def _house(region):
    value = hash16(region, 508)
    if value % 3:
        return None
    x = region * REGION_COLUMNS + 18 + value % 112
    y, biome = terrain.info(x)
    if biome not in (terrain.PLAINS, terrain.FOREST) or y > terrain.SEA + 12:
        return None
    floor = max(terrain.surface_at(x + dx) for dx in range(8))
    return x, floor, value


def _loot(value):
    state = [None, 0, 0] * 9
    state[0:3] = [SEEDS, 3 + value % 4, 0]
    state[3:6] = [WHEAT_ITEM, 1 + value % 3, 0]
    state[6:9] = [STICK, 2, 0]
    coal = value % 3
    if coal:
        state[9:12] = [COAL_ITEM, coal, 0]
    return tuple(state)


def decorate_chunk(cx, columns):
    x0 = cx * terrain.CH
    x1 = x0 + terrain.CH
    chests = []
    first = x0 // REGION_COLUMNS - 1
    last = x1 // REGION_COLUMNS + 1
    for region in range(first, last + 1):
        house = _house(region)
        if house is None:
            continue
        x, floor, value = house

        def put(wx, y, block):
            if x0 <= wx < x1 and 0 <= y < terrain.WORLD_H:
                columns[wx - x0][y] = block

        for dx in range(8):
            ground = terrain.surface_at(x + dx)
            for gy in range(ground, floor):
                put(x + dx, gy, DIRT)
            put(x + dx, floor, OAK_PLANKS)
            for dy in (1, 2, 3):
                block = OAK_LOG if dx in (0, 7) else OAK_PLANKS
                if dx in (3, 4) and dy < 3:
                    block = AIR
                put(x + dx, floor + dy, block)
            put(x + dx, floor + 4, OAK_PLANKS)
        for wx in range(x + 10, x + 17):
            gy = terrain.surface_at(wx)
            if abs(gy - floor) > 2:
                continue
            put(wx, gy, FARMLAND)
            if wx == x + 13:
                put(wx, gy, WATER)
        chest_x = x + 1
        chest_y = floor + 1
        put(chest_x, chest_y, CHEST)
        if x0 <= chest_x < x1:
            chests.append((chest_x, chest_y, _loot(value)))
    return chests


def village_near(x, radius):
    first = (x - radius) // REGION_COLUMNS - 1
    last = (x + radius) // REGION_COLUMNS + 1
    for region in range(first, last + 1):
        house = _house(region)
        if house is not None and abs(house[0] - x) <= radius:
            return True
    return False
