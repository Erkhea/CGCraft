import world.world as world
from core.blocks import AIR, GRASS, DIRT, FARMLAND, WHEAT_BLOCKS
from core.blocks import CARROT, CARROT_BLOCKS, POTATO, POTATO_BLOCKS
from core.blocks import SEEDS, WHEAT_ITEM, is_crop, tool_kind

CROPS = ((SEEDS, WHEAT_BLOCKS, WHEAT_ITEM),
         (CARROT, CARROT_BLOCKS, CARROT),
         (POTATO, POTATO_BLOCKS, POTATO))


def is_plantable(item):
    for seed, _, _ in CROPS:
        if item == seed:
            return True
    return False


def _crop_for_seed(seed):
    for plant_item, stages, produce in CROPS:
        if seed == plant_item:
            return stages, produce
    return None, None


def can_till(x, y, item):
    if tool_kind(item) != 4 or world.block_at(x, y) not in (GRASS, DIRT):
        return False
    return world.block_at(x, y + 1) == AIR


def till(x, y, item):
    if not can_till(x, y, item):
        return False
    world.set_block(x, y, FARMLAND)
    return True


def can_plant(x, y, inventory, slot):
    if (not is_plantable(inventory.items[slot])
            or inventory.counts[slot] <= 0
            or world.block_at(x, y) != FARMLAND
            or world.block_at(x, y + 1) != AIR
            or len(world._crop_progress) >= world.MAX_CROPS):
        return False
    return True


def plant(x, y, inventory, slot):
    if not can_plant(x, y, inventory, slot):
        return False
    stages, _ = _crop_for_seed(inventory.items[slot])
    world.set_block(x, y + 1, stages[0])
    inventory.counts[slot] -= 1
    inventory.last_changed = [slot]
    if inventory.counts[slot] <= 0:
        inventory.items[slot] = None
        inventory.counts[slot] = 0
        inventory.damages[slot] = 0
    return True


def harvest(x, y, inventory):
    block = world.block_at(x, y)
    if not is_crop(block):
        return False
    stages = None
    produce = None
    for _, crop_stages, crop_item in CROPS:
        if block in crop_stages:
            stages = crop_stages
            produce = crop_item
            break
    if stages is None:
        return False
    stage = stages.index(block)
    variation = abs(x * 31 + y * 17)
    drops = []
    if stage == len(stages) - 1:
        drops.append((produce, 1 + variation % 2))
        if produce == WHEAT_ITEM:
            drops.append((SEEDS, 1 + (variation // 3) % 3))
    elif produce == WHEAT_ITEM and variation % 3 == 0:
        drops.append((SEEDS, 1))
    if not inventory.give_many(drops):
        return False
    world.set_block(x, y, AIR)
    return True


def grass_drops(x, y):
    if abs(x * 31 + y * 17) % 5 == 0:
        return ((SEEDS, 1),)
    return ()


def can_grow(x, y):
    if not is_crop(world.block_at(x, y)):
        return False
    if world.block_at(x, y - 1) != FARMLAND:
        return False
    if world.block_at(x, y + 1) != AIR or world.block_at(x, y + 2) != AIR:
        return False
    return True
