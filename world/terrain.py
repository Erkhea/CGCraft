# World generation uses horizontal X and vertical Y. Surface values are the
# first air block above the ground.
from core.blocks import AIR, GRASS, DIRT, STONE, WOOD, LEAVES, BEDROCK
from core.blocks import SAND, WATER, SPRUCE_LOG, BIRCH_LOG
from core.blocks import JUNGLE_LOG, ACACIA_LOG, DARK_OAK_LOG
from core.noise import hash16, noise1, noise2
import core.noise as noise_module
from core.world_options import WORLD_DEFAULT, WORLD_SUPERFLAT
import world.caves as caves
import world.ores as ores
import world.lava as lava

WORLD_H = 96
CH = 16
SEA = 62
BASE = 62
SPAWN_Y = 64
DESERT = 0
PLAINS = 1
FOREST = 2
MOUNTAINS = 3
TAIGA = 4
SWAMP = 5
JUNGLE = 6
SAVANNA = 7
SNOWY_TUNDRA = 8
DARK_FOREST = 9
ICE_SPIKES = 10
MUSHROOM_FIELDS = 11

BIOME_CLIMATES = (
    (PLAINS, 95, 175, 70, 170, 200),
    (FOREST, 80, 190, 125, 240, 240),
    (DESERT, 145, 255, 0, 120, 255),
    (TAIGA, 10, 120, 80, 220, 235),
    (MOUNTAINS, 35, 225, 35, 225, 75),
    (SWAMP, 100, 225, 145, 255, 320),
    (JUNGLE, 180, 255, 125, 255, 255),
    (SAVANNA, 155, 245, 25, 145, 215),
    (SNOWY_TUNDRA, 0, 75, 40, 145, 225),
    (DARK_FOREST, 45, 140, 155, 220, 195),
    (ICE_SPIKES, 25, 85, 155, 255, 500),
    (MUSHROOM_FIELDS, 75, 145, 180, 255, 255)
)
BIOME_TERRAIN = (
    (PLAINS, 0, 4, 0, 128),
    (FOREST, 0, 6, 0, 160),
    (DESERT, 1, 4, 0, 145),
    (TAIGA, 0, 7, 0, 180),
    (MOUNTAINS, 2, 15, 30, 255),
    (SWAMP, -3, 2, 0, 48),
    (JUNGLE, 2, 10, 4, 185),
    (SAVANNA, 1, 4, 0, 120),
    (SNOWY_TUNDRA, -1, 4, 0, 96),
    (DARK_FOREST, 1, 8, 0, 160),
    (ICE_SPIKES, 1, 7, 5, 110),
    (MUSHROOM_FIELDS, 1, 5, 0, 96)
)
BIOME_WEIGHT_INDEX = (2, 0, 1, 4, 3, 5, 6, 7, 8, 9, 10, 11)
BIOME_VEGETATION = (
    (PLAINS, 2, 4, 6, 255, 0, 0, 0, 0, 0),
    (FOREST, 6, 4, 7, 170, 85, 0, 0, 0, 0),
    (DESERT, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    (TAIGA, 4, 4, 7, 0, 0, 255, 0, 0, 0),
    (MOUNTAINS, 1, 3, 5, 0, 0, 255, 0, 0, 0),
    (SWAMP, 3, 4, 6, 255, 0, 0, 0, 0, 0),
    (JUNGLE, 7, 6, 9, 0, 0, 0, 255, 0, 0),
    (SAVANNA, 2, 4, 6, 0, 0, 0, 0, 255, 0),
    (SNOWY_TUNDRA, 1, 3, 5, 0, 0, 255, 0, 0, 0),
    (DARK_FOREST, 7, 5, 8, 0, 0, 0, 0, 0, 255),
    (ICE_SPIKES, 0, 0, 0, 0, 0, 255, 0, 0, 0),
    (MUSHROOM_FIELDS, 0, 0, 0, 255, 0, 0, 0, 0, 0)
)

TREE_CELL = 6
CAVE_TOP = 2
FLAT_R = 12
CLIMATE_NEIGHBOR_DISTANCE = 192
CLIMATE_CACHE_LIMIT = 512
BIOME_CACHE_LIMIT = 256
WATER_CACHE_LIMIT = 256
INFO_CACHE_LIMIT = 400
_info = {}
_climate_cache = {}
_biome_cache = {}
_water_cache = {}
_world_type = WORLD_DEFAULT
_cache_seed = noise_module.SEED
_cache_stats = {"hits": 0, "misses": 0, "clears": 0}


def reset_cache():
    global _cache_seed
    _info.clear()
    _climate_cache.clear()
    _biome_cache.clear()
    _water_cache.clear()
    _cache_stats["clears"] += 1
    _cache_stats["hits"] = 0
    _cache_stats["misses"] = 0
    _cache_seed = noise_module.SEED


def cache_stats():
    hits = _cache_stats["hits"]
    misses = _cache_stats["misses"]
    total = hits + misses
    return {
        "hits": hits,
        "misses": misses,
        "hit_percent": hits * 100 // total if total else 0,
        "clears": _cache_stats["clears"],
        "info": len(_info),
        "climate": len(_climate_cache),
        "biome": len(_biome_cache),
        "water": len(_water_cache),
    }


def reset_cache_stats():
    _cache_stats["hits"] = 0
    _cache_stats["misses"] = 0
    _cache_stats["clears"] = 0


def _ensure_seed_cache():
    if _cache_seed != noise_module.SEED:
        reset_cache()


def _climate(x, y=None):
    if y is None:
        y = SEA
    key = (x, y)
    value = _climate_cache.get(key)
    if value is not None:
        _cache_stats["hits"] += 1
        return value
    _cache_stats["misses"] += 1
    if len(_climate_cache) >= CLIMATE_CACHE_LIMIT:
        _climate_cache.clear()
        _cache_stats["clears"] += 1
    temperature = (
        noise2(x, y, 4096, 48, 401) * 5
        + noise2(x, y, 1536, 24, 402) * 3
        + noise2(x, y, 320, 12, 403)
    ) // 9
    humidity = (
        noise2(x, y, 3584, 40, 411) * 5
        + noise2(x, y, 896, 20, 412) * 3
        + noise2(x, y, 224, 10, 413)
    ) // 9
    temperature = max(0, min(255,
                             128 + (temperature - 128) * 3 // 2))
    humidity = max(0, min(255,
                           128 + (humidity - 128) * 3 // 2))
    cold = max(0, 90 - temperature)
    if cold:
        cold_humidity = noise2(x, y, 2048, 32, 414)
        if cold_humidity > 160:
            humidity += cold * (cold_humidity - 160) // 255
            humidity = min(255, humidity)
    value = (temperature, humidity)
    _climate_cache[key] = value
    return value


def _climate_fit(value, lower, upper):
    center = (lower + upper) // 2
    radius = max(1, (upper - lower) // 2)
    distance = abs(value - center)
    if distance <= radius:
        return 32 + (radius - distance) * 223 // radius
    fade = max(64, radius)
    remaining = radius + fade - distance
    if remaining <= 0:
        return 0
    return remaining * 32 // fade


def _biome_data(x):
    value = _biome_cache.get(x)
    if value is not None:
        _cache_stats["hits"] += 1
        return value
    _cache_stats["misses"] += 1
    if len(_biome_cache) >= BIOME_CACHE_LIMIT:
        _biome_cache.clear()
        _cache_stats["clears"] += 1
    samples = (
        (x - CLIMATE_NEIGHBOR_DISTANCE, 1),
        (x, 2),
        (x + CLIMATE_NEIGHBOR_DISTANCE, 1)
    )
    scores = [0] * len(BIOME_CLIMATES)
    for sample_x, sample_weight in samples:
        temperature, humidity = _climate(sample_x, SEA)
        for index in range(len(BIOME_CLIMATES)):
            climate = BIOME_CLIMATES[index]
            temp_fit = _climate_fit(temperature, climate[1], climate[2])
            humidity_fit = _climate_fit(humidity, climate[3], climate[4])
            fit = temp_fit * humidity_fit // 255
            scores[index] += fit * climate[5] * sample_weight // 255
    total = sum(scores)
    if total == 0:
        temperature, humidity = _climate(x, SEA)
        best_index = 0
        best_distance = None
        for index in range(len(BIOME_CLIMATES)):
            climate = BIOME_CLIMATES[index]
            temp_distance = max(climate[1] - temperature, 0,
                                temperature - climate[2])
            humidity_distance = max(climate[3] - humidity, 0,
                                    humidity - climate[4])
            distance = temp_distance + humidity_distance
            if best_distance is None or distance < best_distance:
                best_index = index
                best_distance = distance
        scores[best_index] = 1
        total = 1
    influences = [score * 255 // total for score in scores]
    dominant_index = 0
    for index in range(1, len(influences)):
        if influences[index] > influences[dominant_index]:
            dominant_index = index
    influences[dominant_index] += 255 - sum(influences)
    value = (BIOME_CLIMATES[dominant_index][0], tuple(influences))
    _biome_cache[x] = value
    return value


def _biome_weight(influences, biome):
    return influences[BIOME_WEIGHT_INDEX[biome]]


def _continental_noise(x):
    y = SEA
    return (
        noise2(x, y, 6144, 48, 301) * 5
        + noise2(x, y, 3072, 24, 302) * 3
        + noise2(x, y, 1024, 12, 303) * 2
    ) // 10


def _terrain_height(x, influences):
    offset = 0
    roughness = 0
    mountain_strength = 0
    continental_scale = 0
    for index in range(len(BIOME_TERRAIN)):
        properties = BIOME_TERRAIN[index]
        weight = influences[index]
        offset += weight * properties[1]
        roughness += weight * properties[2]
        mountain_strength += weight * properties[3]
        continental_scale += weight * properties[4]
    offset //= 255
    roughness //= 255
    mountain_strength //= 255
    continental_scale //= 255

    continental = _continental_noise(x)
    y = SEA
    inland = noise2(x, y, 2048, 24, 304)
    erosion = noise2(x, y, 512, 16, 305)
    detail = noise2(x, y, 80, 8, 306) - 128
    mountain_region = noise2(x, y, 1024, 20, 307)
    ridge = abs(noise2(x, y, 320, 10, 308) - 128)
    plateau = noise2(x, y, 896, 18, 309)
    dunes = abs(noise2(x, y, 192, 8, 310) - 128)

    height = BASE + offset + 4
    height += ((continental - 128) * continental_scale
               // (128 * 8))
    height += ((inland - 128) * continental_scale
               // (128 * 28))
    height += (erosion - 128) // 42
    height += detail * roughness * (64 + erosion // 2) // (128 * 192)
    height += (mountain_strength * ridge * mountain_region
               // (128 * 128))
    if plateau > 218:
        height += (plateau - 218) // 4
    island = noise2(x, y, 768, 16, 311)
    if island > 210 and continental < 128:
        height += (island - 210) * (128 - continental) // 255
    desert = _biome_weight(influences, DESERT)
    height += dunes * desert // (128 * 40)
    return height


def _water_profile(x, influences):
    value = _water_cache.get(x)
    if value is not None:
        _cache_stats["hits"] += 1
        return value
    _cache_stats["misses"] += 1
    if len(_water_cache) >= WATER_CACHE_LIMIT:
        _water_cache.clear()
        _cache_stats["clears"] += 1
    swamp = _biome_weight(influences, SWAMP)
    desert = _biome_weight(influences, DESERT)
    y = SEA
    river_field = (
        noise2(x, y, 1536, 32, 312) * 4
        + noise2(x, y, 448, 16, 313) * 3
        + noise2(x, y, 128, 8, 314)
    ) // 8
    river_width = 8 + noise2(x, y, 640, 14, 315) // 12 + swamp // 24
    river_distance = abs(river_field - 128)
    river = 0
    if river_distance < river_width:
        river = (river_width - river_distance) * 255 // river_width
    river = river * (255 - desert * 3 // 5) // 255

    small_lake = noise2(x, y, 256, 12, 319)
    large_lake = noise2(x, y, 2048, 28, 320)
    small_threshold = 232 - swamp // 4 + desert // 5
    large_threshold = 246 - swamp // 5 + desert // 8
    small_weight = 0
    if small_lake > small_threshold:
        small_weight = ((small_lake - small_threshold) * 255
                        // max(1, 255 - small_threshold))
    large_weight = 0
    if large_lake > large_threshold:
        large_weight = ((large_lake - large_threshold) * 255
                        // max(1, 255 - large_threshold))
    lake = max(small_weight, large_weight)
    lake = lake * (255 - desert * 3 // 4) // 255
    if swamp > desert:
        lake_floor = SEA - 1 - noise2(x, y, 96, 8, 321) // 128
    elif large_weight > small_weight:
        lake_floor = SEA - 4 - noise2(x, y, 192, 12, 322) // 64
    else:
        lake_floor = SEA - 2 - noise2(x, y, 96, 8, 323) // 64
    value = (river, lake, lake_floor)
    _water_cache[x] = value
    return value


def _cold_weight(x, surf, influences):
    desert = _biome_weight(influences, DESERT)
    snow_biomes = (_biome_weight(influences, SNOWY_TUNDRA)
                   + _biome_weight(influences, ICE_SPIKES))
    if desert >= snow_biomes:
        snow_biomes = 0
    temperature = _climate(x, surf)[0]
    effective_temperature = temperature - max(0, surf - SEA) * 3
    cold = 0
    if effective_temperature < 90:
        cold = (90 - effective_temperature) * 3
    return min(255, snow_biomes + cold)


def _surface_profile(x, surf, influences):
    desert = _biome_weight(influences, DESERT)
    coast = 0
    if surf <= SEA + 1:
        coast = (_biome_weight(influences, PLAINS)
                 + _biome_weight(influences, FOREST)
                 + _biome_weight(influences, TAIGA)
                 + _biome_weight(influences, SAVANNA))
    sand = min(255, desert + coast * 3 // 4)
    roll = noise1(x, 64, 324)
    if roll < sand:
        return SAND, SAND, desert
    roll -= sand

    mountain = _biome_weight(influences, MOUNTAINS)
    cold = _cold_weight(x, surf, influences)
    stone_chance = min(255, mountain + max(0, cold - 180) // 2)
    if roll < stone_chance:
        return STONE, STONE, desert

    river, _, _ = _water_profile(x, influences)
    if river and noise1(x, 24, 325) < river * 2 // 3:
        if noise1(x, 16, 326) < 128:
            return SAND, SAND, desert
        return DIRT, DIRT, desert
    return GRASS, DIRT, desert


def set_world_type(world_type):
    global _world_type
    if (not isinstance(world_type, int) or isinstance(world_type, bool)
            or world_type not in (WORLD_DEFAULT, WORLD_SUPERFLAT)):
        raise ValueError("Invalid world type")
    _world_type = world_type
    reset_cache()


def world_type():
    return _world_type


def info(x):
    _ensure_seed_cache()
    if _world_type == WORLD_SUPERFLAT:
        return SPAWN_Y, PLAINS
    value = _info.get(x)
    if value is not None:
        _cache_stats["hits"] += 1
        return value
    _cache_stats["misses"] += 1
    if len(_info) >= INFO_CACHE_LIMIT:
        _info.clear()
        _cache_stats["clears"] += 1
    biome, influences = _biome_data(x)
    height = _terrain_height(x, influences)
    river, lake, lake_floor = _water_profile(x, influences)
    if height > lake_floor:
        height -= (height - lake_floor) * lake // 255
    river_floor = SEA - 5 - noise2(x, SEA, 128, 8, 327) // 128
    if height > river_floor:
        height -= (height - river_floor) * river // 255
    height = max(48, min(92, height))
    ax = abs(x)
    if ax < FLAT_R:
        biome = PLAINS
        weight = max(0, ax - 4)
        height = SPAWN_Y + (height - SPAWN_Y) * weight // 8
    value = (height, biome)
    _info[x] = value
    return value


def _vegetation_value(influences, property_index):
    value = 0
    for index in range(len(BIOME_VEGETATION)):
        properties = BIOME_VEGETATION[index]
        value += influences[index] * properties[property_index]
    return value // 255


def _tree_bounds(influences):
    weight = 0
    min_height = 0
    max_height = 0
    for index in range(len(BIOME_VEGETATION)):
        properties = BIOME_VEGETATION[index]
        tree_weight = influences[index] * properties[1]
        weight += tree_weight
        min_height += tree_weight * properties[2]
        max_height += tree_weight * properties[3]
    if weight == 0:
        return 0, 0
    return min_height // weight, max_height // weight


def trunk(cx):
    if -4 < cx < 4:
        return 0
    surf, _ = info(cx)
    if surf < SEA + 2:
        return 0
    _, influences = _biome_data(cx)
    chance = _vegetation_value(influences, 1)
    chance = chance * (64 + noise1(cx, 144, 328) // 2) // 128
    if chance > 8:
        chance = 8
    if chance == 0:
        return 0
    cell = cx // TREE_CELL
    if cx - cell * TREE_CELL != 1 + hash16(cell, 2) % 4:
        return 0
    value = hash16(cell, 3)
    if value % 8 >= chance:
        return 0
    min_height, max_height = _tree_bounds(influences)
    if min_height == 0:
        return 0
    return min_height + (value >> 6) % (max_height - min_height + 1)


def tree_blocks(x):
    _, influences = _biome_data(x)
    species_weights = [0] * 6
    for index in range(len(BIOME_VEGETATION)):
        properties = BIOME_VEGETATION[index]
        for species in range(6):
            species_weights[species] += influences[index] * properties[4 + species]
    total = sum(species_weights)
    if total == 0:
        return WOOD, LEAVES
    roll = hash16(x, 329) % total
    species = 0
    for species in range(len(species_weights)):
        weight = species_weights[species]
        if roll < weight:
            break
        roll -= weight
    if species == 1:
        return BIRCH_LOG, LEAVES
    if species == 2:
        return SPRUCE_LOG, LEAVES
    if species == 3:
        return JUNGLE_LOG, LEAVES
    if species == 4:
        return ACACIA_LOG, LEAVES
    if species == 5:
        return DARK_OAK_LOG, LEAVES
    return WOOD, LEAVES


def _leaf(col, y, surf, leaves):
    if y >= surf and y < WORLD_H and col[y] == AIR:
        col[y] = leaves


def surface_at(x):
    return info(x)[0]


def chunk(cx):
    x0 = cx * CH
    cols = []
    if _world_type == WORLD_SUPERFLAT:
        for _ in range(CH):
            col = [0] * WORLD_H
            col[0] = BEDROCK
            for y in range(1, SPAWN_Y - 4):
                col[y] = STONE
            for y in range(SPAWN_Y - 4, SPAWN_Y - 1):
                col[y] = DIRT
            col[SPAWN_Y - 1] = GRASS
            cols.append(col)
        return cols

    ymax = []
    surface_levels = []
    for i in range(CH):
        x = x0 + i
        surf, _ = info(x)
        _, influences = _biome_data(x)
        top, layer, desert_weight = _surface_profile(x, surf, influences)
        col = [0] * WORLD_H
        col[0] = BEDROCK
        for y in range(1, surf):
            depth = surf - 1 - y
            if depth == 0:
                col[y] = top
            elif depth < CAVE_TOP:
                col[y] = layer
            elif (top == SAND and depth < 8
                  and hash16(x, 330) % 255 < desert_weight):
                col[y] = SAND
            else:
                col[y] = STONE
        for y in range(surf, SEA):
            col[y] = WATER
        cols.append(col)
        surface_levels.append(surf)
        ymax.append(surf - 3)

    pools = caves.carve(cols, ymax, cx)
    ores.place(cols, cx, surface_levels)
    lava.place(cols, cx, pools)
    for i in range(CH):
        x = x0 + i
        surf = info(x)[0]
        col = cols[i]
        for dx in range(-2, 3):
            tree_height = trunk(x + dx)
            if tree_height:
                tree_top = info(x + dx)[0] + tree_height - 1
                _, leaves = tree_blocks(x + dx)
                _leaf(col, tree_top - 1, surf, leaves)
                _leaf(col, tree_top, surf, leaves)
                if -1 <= dx <= 1:
                    _leaf(col, tree_top + 1, surf, leaves)
                if dx == 0:
                    _leaf(col, tree_top + 2, surf, leaves)
        tree_height = trunk(x)
        if tree_height:
            log, _ = tree_blocks(x)
            for y in range(surf, min(surf + tree_height, WORLD_H)):
                col[y] = log
    return cols
