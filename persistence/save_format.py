from core.blocks import INVENTORY_SLOTS
from core.blocks import STICK, COAL_ITEM, DIAMOND_ITEM, IRON_INGOT, GOLD_INGOT
from core.blocks import APPLE, LEATHER, RAW_BEEF, COOKED_BEEF, RAW_PORK, COOKED_PORK
from core.blocks import RAW_CHICKEN, COOKED_CHICKEN, RAW_MUTTON, COOKED_MUTTON
from core.blocks import FEATHER, WOOL, STRING, BONE, ARROW, ROTTEN_FLESH
from core.blocks import SEEDS, WHEAT_ITEM, BREAD, EGG, COOKED_EGG
from core.blocks import CARROT, POTATO
from core.blocks import EMERALD, DRAGON_EGG, ENDER_PEARL, QUARTZ_ITEM
from core.blocks import BUCKET, WATER_BUCKET, LAVA_BUCKET
from core.blocks import is_block, armor_slot, tool_kind, tool_max_durability
from inventory.items import stack_limit
import inventory.smelting as smelting
import world.terrain as terrain
import world.world as world
from core.world_options import (DIFFICULTY_HARD, GAMEMODE_CREATIVE,
                           WORLD_SUPERFLAT)

VERSION = 7
_ITEMS = (STICK, COAL_ITEM, DIAMOND_ITEM, IRON_INGOT, GOLD_INGOT, APPLE,
          LEATHER, RAW_BEEF, COOKED_BEEF, RAW_PORK, COOKED_PORK,
          RAW_CHICKEN, COOKED_CHICKEN, RAW_MUTTON, COOKED_MUTTON,
          FEATHER, WOOL, STRING, BONE, ARROW, ROTTEN_FLESH, SEEDS,
          WHEAT_ITEM, BREAD, EGG, COOKED_EGG, CARROT, POTATO,
          EMERALD, DRAGON_EGG,
          ENDER_PEARL, QUARTZ_ITEM, BUCKET, WATER_BUCKET, LAVA_BUCKET)


def integer(value, low, high):
    return (isinstance(value, int) and not isinstance(value, bool)
            and low <= value <= high)


def item(value):
    return (value is None or is_block(value)
            or (isinstance(value, int) and not isinstance(value, bool)
                and (value in _ITEMS or tool_kind(value) >= 0
                     or armor_slot(value) >= 0)))


def _slots(items, counts, length, damages=None):
    if not isinstance(items, tuple) or len(items) != length:
        return False
    if not isinstance(counts, tuple) or len(counts) != length:
        return False
    if damages is not None and (not isinstance(damages, tuple)
                                or len(damages) != length):
        return False
    for i in range(len(items)):
        value = items[i]
        count = counts[i]
        if not item(value) or not integer(count, 0, 64):
            return False
        if (value is None) != (count == 0):
            return False
        if value is not None and count > stack_limit(value):
            return False
        if damages is not None:
            damage = damages[i]
            maximum = tool_max_durability(value)
            if not integer(damage, 0, maximum):
                return False
            if maximum == 0 and damage != 0:
                return False
    return True


def _furnaces(values):
    if not isinstance(values, tuple) or len(values) > 10000:
        return False
    last = None
    for entry in values:
        if not isinstance(entry, tuple) or len(entry) != 3:
            return False
        x, y, state = entry
        if (not integer(x, -1000000, 1000000)
                or not integer(y, 0, terrain.WORLD_H - 1)
                or (last is not None and (x, y) <= last)):
            return False
        if not isinstance(state, tuple) or len(state) != 9:
            return False
        if (not item(state[0]) or not integer(state[1], 0, 64)
                or (state[0] is None) != (state[1] == 0)
                or state[0] is not None
                and state[0] not in smelting.SMELTING_RECIPES):
            return False
        if (not item(state[2]) or not integer(state[3], 0, 64)
                or (state[2] is None) != (state[3] == 0)
                or state[2] is not None and smelting.fuel_ticks(state[2]) == 0):
            return False
        if (not item(state[4]) or not integer(state[5], 0, 64)
                or (state[4] is None) != (state[5] == 0)
                or state[4] is not None
                and state[4] not in smelting.SMELTING_RECIPES.values()):
            return False
        if (not integer(state[6], 0, 39)
                or not integer(state[7], 0, 320)
                or not integer(state[8], 0, 320)
                or state[7] > state[8]):
            return False
        last = (x, y)
    return True


def _mobs(values):
    if not isinstance(values, tuple) or len(values) != 3:
        return False
    ticks, cooldown, mobs = values
    if (not integer(ticks, 0, 1000000000)
            or not integer(cooldown, 0, 8)
            or not isinstance(mobs, tuple) or len(mobs) > 12):
        return False
    for state in mobs:
        if not isinstance(state, tuple) or len(state) != 9:
            return False
        if (not integer(state[0], 0, 7)
                or not integer(state[1], -10000000, 10000000)
                or not integer(state[2], 0, terrain.WORLD_H * world.TILE_SIZE)
                or not integer(state[3], 1, 20)
                or not integer(state[4], -1, 1) or state[4] == 0
                or not integer(state[5], 0, 1000000000)
                or not integer(state[6], 0, 50)
                or not integer(state[7], 0, 1000000000)
                or not integer(state[8], 0, 1000)):
            return False
    return True


def _crops(values):
    if not isinstance(values, tuple) or len(values) > world.MAX_CROPS:
        return False
    last = None
    for entry in values:
        if not isinstance(entry, tuple) or len(entry) != 3:
            return False
        x, y, progress = entry
        if (not integer(x, -1000000, 1000000)
                or not integer(y, 0, terrain.WORLD_H - 1)
                or not integer(progress, 0, world.CROP_GROW_TICKS)
                or (last is not None and (x, y) <= last)):
            return False
        last = (x, y)
    return True


def _chests(values):
    if not isinstance(values, tuple) or len(values) > 10000:
        return False
    last = None
    for entry in values:
        if not isinstance(entry, tuple) or len(entry) != 3:
            return False
        x, y, state = entry
        if (not integer(x, -1000000, 1000000)
                or not integer(y, 0, terrain.WORLD_H - 1)
                or not isinstance(state, tuple) or len(state) != 27
                or (last is not None and (x, y) <= last)):
            return False
        for index in range(0, 27, 3):
            stored_item, count, damage = state[index:index + 3]
            if (not item(stored_item) or not integer(count, 0, 64)
                    or (stored_item is None) != (count == 0)
                    or stored_item is not None
                    and count > stack_limit(stored_item)
                    or not integer(damage, 0,
                                   tool_max_durability(stored_item))
                    or stored_item is None and damage != 0
                    or tool_max_durability(stored_item) == 0
                    and damage != 0):
                return False
        last = (x, y)
    return True


def valid_payload(data):
    import persistence.save_extra_format as save_extra_format
    if not isinstance(data, tuple) or len(data) != 38:
        return False
    if data[0] != VERSION or not integer(data[1], 0, 65535):
        return False
    if data[2] != (terrain.WORLD_H, world.CH, world.TILE_SIZE,
                   world.SECTION_STEP):
        return False
    if not isinstance(data[3], tuple) or len(data[3]) > 10000:
        return False
    for cx in data[3]:
        if not integer(cx, -1000000, 1000000):
            return False
    if not isinstance(data[4], tuple) or len(data[4]) > 100000:
        return False
    for entry in data[4]:
        if not isinstance(entry, tuple) or len(entry) != 2:
            return False
        x, changes = entry
        if not integer(x, -1000000, 1000000):
            return False
        if not isinstance(changes, tuple) or len(changes) > terrain.WORLD_H:
            return False
        last_y = -1
        for change in changes:
            if (not isinstance(change, tuple) or len(change) != 2
                    or not integer(change[0], 0, terrain.WORLD_H - 1)
                    or change[0] <= last_y or not is_block(change[1])):
                return False
            last_y = change[0]
    if (not integer(data[5], -1000000, 1000000)
            or not integer(data[6], 0, world.SECTION_WIDTH)
            or not integer(data[7], 0, terrain.WORLD_H * world.TILE_SIZE)
            or not integer(data[8], 0, 2)):
        return False
    if (not integer(data[9], 0, 20) or not integer(data[10], 0, 20)
            or not integer(data[11], 0, 20)
            or not integer(data[12], 0, 1000000)
            or not integer(data[13], 0, 1000000000)
            or not isinstance(data[14], bool)):
        return False
    if not _slots(data[15], data[16], INVENTORY_SLOTS, data[27]):
        return False
    if not isinstance(data[17], tuple) or len(data[17]) != 4:
        return False
    for slot in range(4):
        if data[17][slot] is not None and armor_slot(data[17][slot]) != slot:
            return False
    if not _slots(data[18], data[19], 4, data[28]):
        return False
    if not _slots(data[20], data[21], 9, data[29]):
        return False
    if not integer(data[22], 0, 2):
        return False
    if (not integer(data[23], -4, 4) or not integer(data[24], -4, 4)
            or data[23] * data[23] + data[24] * data[24] > 20):
        return False
    flags = data[25]
    if not isinstance(flags, tuple) or len(flags) != 8:
        return False
    if (not isinstance(flags[0], bool) or not isinstance(flags[1], bool)
            or not integer(flags[2], -1, 1) or flags[2] == 0
            or not integer(flags[3], 0, 1000000000)
            or not integer(flags[4], 0, 1)
            or not integer(flags[5], -6, 4)
            or not integer(flags[6], 0, 1000000000)
            or not isinstance(flags[7], bool)):
        return False
    screen = data[26]
    if not isinstance(screen, tuple) or len(screen) != 7:
        return False
    if (not isinstance(screen[0], bool)
            or screen[1] not in ("inventory", "table", "furnace", "chest",
                                 "trade")):
        return False
    limit = {"inventory": 38, "table": 39, "furnace": 32,
             "chest": 42, "trade": 36}[screen[1]]
    if not integer(screen[2], 0, limit) or not item(screen[3]):
        return False
    if (not integer(screen[4], 0, 64)
            or (screen[3] is None) != (screen[4] == 0)):
        return False
    if (not integer(screen[5], 0, tool_max_durability(screen[3]))
            or screen[3] is None and screen[5] != 0):
        return False
    if screen[1] in ("furnace", "chest", "trade"):
        y_max = (terrain.WORLD_H * world.TILE_SIZE if screen[1] == "trade"
                 else terrain.WORLD_H - 1)
        if (not isinstance(screen[6], tuple) or len(screen[6]) != 2
                or not integer(screen[6][0], -1000000, 1000000)
                or not integer(screen[6][1], 0, y_max)):
            return False
    elif screen[6] is not None:
        return False
    if (not _furnaces(data[30]) or not _mobs(data[31])
            or not _crops(data[32]) or not integer(data[33], 0, 19)
            or not _chests(data[34])
            or not save_extra_format.valid_drops(data[35])
            or not save_extra_format.valid_dimensions(data[36])):
        return False
    options = data[37]
    if (not isinstance(options, tuple) or len(options) != 3
            or not integer(options[0], 0, DIFFICULTY_HARD)
            or not integer(options[1], 0, GAMEMODE_CREATIVE)
            or not integer(options[2], 0, WORLD_SUPERFLAT)):
        return False
    return True


def checksum(text):
    value = 0
    for char in text:
        value = (value * 33 + ord(char)) % 65521
    return value
