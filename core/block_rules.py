import core.blocks as blocks


def tool_kind(item):
    for kind in range(len(blocks.TOOL_IDS)):
        if item in blocks.TOOL_IDS[kind]:
            return kind
    return -1


def tool_tier(item):
    kind = tool_kind(item)
    if kind < 0:
        return -1
    return blocks.TOOL_IDS[kind].index(item)


def tool_item(kind, tier):
    return blocks.TOOL_IDS[kind][tier]


def is_block(item):
    return (isinstance(item, int) and not isinstance(item, bool)
            and item in blocks.BLOCK_IDS)


def is_crop(block):
    return block in blocks.ALL_CROP_BLOCKS


def armor_slot(item):
    for slot in range(4):
        if item in blocks.ARMOR_SLOT_ITEMS[slot]:
            return slot
    return -1


def armor_material(item):
    slot = armor_slot(item)
    if slot < 0:
        return -1
    return blocks.ARMOR_SLOT_ITEMS[slot].index(item)


def armor_points(item):
    slot = armor_slot(item)
    if slot < 0:
        return 0
    return blocks.ARMOR_POINTS[slot][armor_material(item)]


def tool_max_durability(item):
    tier = tool_tier(item)
    if tier < 0:
        return 0
    return blocks.TOOL_DURABILITY[tier]


def tool_attack_damage(item):
    kind = tool_kind(item)
    tier = tool_tier(item)
    if kind < 0:
        return 1
    if kind == 3:
        return (4, 5, 6, 7, 4)[tier]
    if kind == 4:
        return 1
    return (2, 3, 4, 5, 2)[tier]


def can_harvest(block, tool):
    need = blocks.NEED_TIER[block]
    if need < 0:
        return True
    tier = tool_tier(tool)
    return (tool_kind(tool) == 0 and tier >= 0
            and blocks.HARVEST_LEVEL[tier] >= need)


def mine_frames(block, tool):
    n = blocks.HARDNESS[block]
    if n <= 0:
        return 0
    kind = blocks.BEST_KIND[block]
    tier = tool_tier(tool)
    if kind >= 0 and tool_kind(tool) == kind and tier >= 0:
        n = n // blocks.TIER_SPEED[tier]
    if n < 2:
        n = 2
    return n


def drops_for(block, tool, x, y):
    if not can_harvest(block, tool):
        return blocks.AIR
    if block == blocks.LEAVES:
        if (x * 7 + y * 13 + x * y) % 9 == 0:
            return blocks.APPLE
        return blocks.AIR
    return blocks.DROPS[block]


def color(block_id):
    return blocks.BLOCK_COLORS[block_id]


def edge_color(block_id):
    return blocks.BLOCK_EDGES[block_id]


def is_solid(block_id):
    return blocks.BLOCK_SOLID[block_id]


def is_fluid(block_id):
    return block_id == blocks.WATER or block_id == blocks.LAVA
