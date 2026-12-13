AIR = 0
GRASS = 1
DIRT = 2
STONE = 3
WOOD = 4
LEAVES = 5
BEDROCK = 6
SAND = 7
WATER = 8
COAL = 9
IRON = 10
GOLD = 11
DIAMOND = 12
LAVA = 13
OAK_LOG = WOOD
SPRUCE_LOG = 14
BIRCH_LOG = 15
JUNGLE_LOG = 16
ACACIA_LOG = 17
DARK_OAK_LOG = 18
OAK_PLANKS = 19
SPRUCE_PLANKS = 20
BIRCH_PLANKS = 21
JUNGLE_PLANKS = 22
ACACIA_PLANKS = 23
DARK_OAK_PLANKS = 24
CRAFTING_TABLE = 25
COBBLESTONE = 26
FURNACE = 33
FARMLAND = 74
WHEAT_BASE = 75
WHEAT_BLOCKS = tuple(range(WHEAT_BASE, WHEAT_BASE + 8))
CHEST = 83
NETHERRACK = 84
GLOWSTONE = 85
QUARTZ_ORE = 86
END_STONE = 87
OBSIDIAN = 88
NETHER_PORTAL = 89
END_PORTAL = 90
CARROT_BASE = 91
CARROT_BLOCKS = tuple(range(CARROT_BASE, CARROT_BASE + 8))
POTATO_BASE = CARROT_BASE + 8
POTATO_BLOCKS = tuple(range(POTATO_BASE, POTATO_BASE + 8))
CARROT = 142
POTATO = 143
NUM_BLOCKS = POTATO_BASE + 8
BLOCK_IDS = tuple(range(27)) + (FURNACE,) + tuple(range(FARMLAND, NUM_BLOCKS))
ALL_CROP_BLOCKS = WHEAT_BLOCKS + CARROT_BLOCKS + POTATO_BLOCKS

# Central base-36 block registry. Every block uses an immutable,
# two-character code for chunk files. Codes correspond to existing numeric
# block IDs and therefore will not change when blocks are added.
BLOCK_CODE_TO_ID = {}
BLOCK_ID_TO_CODE = {}
for _block_id in range(NUM_BLOCKS):
    _decimal = _block_id
    _code = ("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
             [_decimal // 36]) + (
        "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[_decimal % 36])
    BLOCK_ID_TO_CODE[_block_id] = _code
    BLOCK_CODE_TO_ID[_code] = _block_id


def block_code(block_id):
    if isinstance(block_id, int) and not isinstance(block_id, bool):
        code = BLOCK_ID_TO_CODE.get(block_id)
        if code is not None:
            return code
    return "ZZ"


def block_id_from_code(code):
    if not isinstance(code, str) or len(code) != 2:
        return AIR
    return BLOCK_CODE_TO_ID.get(code.upper(), AIR)
# Items (cannot be placed)
STICK = 27
COAL_ITEM = 28
DIAMOND_ITEM = 29
IRON_INGOT = 30
GOLD_INGOT = 31
APPLE = 32
LEATHER = 34
RAW_BEEF = 35
COOKED_BEEF = 36
RAW_PORK = 37
COOKED_PORK = 38
RAW_CHICKEN = 39
TOOL_BASE = 40
COOKED_CHICKEN = 65
RAW_MUTTON = 66
COOKED_MUTTON = 67
FEATHER = 68
WOOL = 69
STRING = 70
BONE = 71
ARROW = 72
ROTTEN_FLESH = 73
SEEDS = 130
WHEAT_ITEM = 131
BREAD = 132
EGG = 133
COOKED_EGG = 134
EMERALD = 135
DRAGON_EGG = 136
ENDER_PEARL = 137
QUARTZ_ITEM = 138
BUCKET = 139
WATER_BUCKET = 140
LAVA_BUCKET = 141

# Preserve the original wood/stone/iron/diamond IDs; append gold and swords.
TOOL_IDS = ((40, 41, 42, 43, 52),
            (44, 45, 46, 47, 53),
            (48, 49, 50, 51, 54),
            (55, 56, 57, 58, 59),
            (120, 121, 122, 123, 124))
ARMOR_HELMET = 100
ARMOR_CHESTPLATE = 101
ARMOR_LEGGINGS = 102
ARMOR_BOOTS = 103
ARMOR_BASE = 100
ARMOR_SLOT_ITEMS = ((104, 100, 108, 112),
                    (105, 101, 109, 113),
                    (106, 102, 110, 114),
                    (107, 103, 111, 115))
ARMOR_ITEMS = tuple(item for row in ARMOR_SLOT_ITEMS for item in row)
ARMOR_POINTS = ((1, 2, 2, 3), (3, 6, 6, 8),
                (2, 5, 5, 6), (1, 2, 2, 3))

LOG_VARIANTS = (OAK_LOG, SPRUCE_LOG, BIRCH_LOG, JUNGLE_LOG,
                ACACIA_LOG, DARK_OAK_LOG)
PLANK_VARIANTS = (OAK_PLANKS, SPRUCE_PLANKS, BIRCH_PLANKS,
                  JUNGLE_PLANKS, ACACIA_PLANKS, DARK_OAK_PLANKS)
ORES = (COAL, IRON, GOLD, DIAMOND)

HOTBAR_SLOTS = 3
BAG_SLOTS = 27
INVENTORY_SLOTS = HOTBAR_SLOTS + BAG_SLOTS

# Base colours (ores: speckle colour, the block is drawn as stone).
BLOCK_COLORS = (
    (255, 255, 255), (55, 166, 64), (145, 91, 52), (112, 119, 130),
    (110, 80, 42), (36, 128, 44), (45, 45, 52), (232, 214, 140),
    (52, 112, 222), (28, 28, 32), (226, 170, 136), (250, 214, 40),
    (70, 232, 236), (226, 84, 14), (87, 60, 42), (222, 204, 157),
    (167, 112, 78), (171, 91, 48), (69, 45, 28), (176, 128, 79),
    (116, 79, 49), (204, 187, 131), (151, 103, 70), (189, 102, 54),
    (87, 59, 38), (136, 91, 49), (128, 128, 128),
    (100, 100, 100), (100, 100, 100), (100, 100, 100),
    (100, 100, 100), (100, 100, 100), (100, 100, 100),
    (72, 72, 72)
)
BLOCK_COLORS += ((100, 100, 100),) * (FARMLAND - len(BLOCK_COLORS))
BLOCK_COLORS += (
    (111, 73, 43), (63, 154, 52), (75, 171, 53), (87, 187, 56),
    (101, 200, 59), (118, 209, 62), (141, 215, 66), (171, 219, 71),
    (205, 222, 77), (139, 94, 59), (103, 53, 42), (211, 171, 95),
    (192, 191, 181), (224, 214, 157), (120, 63, 47), (163, 128, 207),
    (31, 24, 43)
)
BLOCK_COLORS += (
    (91, 150, 54), (95, 155, 54), (100, 160, 55), (105, 166, 56),
    (111, 172, 57), (117, 178, 58), (123, 184, 59), (231, 126, 48),
    (78, 133, 49), (82, 138, 50), (86, 143, 51), (90, 148, 52),
    (95, 153, 53), (100, 158, 54), (105, 163, 55), (164, 125, 82)
)
LAVA_DOT = (255, 208, 60)
_edges = [(255, 255, 255)]
for _c in BLOCK_COLORS[1:]:
    _edges.append((_c[0] * 3 // 4, _c[1] * 3 // 4, _c[2] * 3 // 4))
_edges[WATER] = BLOCK_COLORS[WATER]
_edges[LAVA] = BLOCK_COLORS[LAVA]
BLOCK_EDGES = tuple(_edges)

_plants = ALL_CROP_BLOCKS + (NETHER_PORTAL, END_PORTAL)
BLOCK_SOLID = tuple([i in BLOCK_IDS and i != AIR and i != WATER and i != LAVA
                     and i not in _plants
                     for i in range(NUM_BLOCKS)])

# Frames you have to hold BREAK to destroy a block by hand. 0 = unbreakable.
_h = [0] * NUM_BLOCKS
for _b, _v in ((GRASS, 10), (DIRT, 10), (STONE, 30), (LEAVES, 4),
               (SAND, 8), (COAL, 40), (IRON, 50), (GOLD, 60),
               (DIAMOND, 80), (CRAFTING_TABLE, 20), (COBBLESTONE, 35)):
    _h[_b] = _v
_h[FURNACE] = 45
_h[FARMLAND] = 8
_h[CHEST] = 12
_h[NETHERRACK] = 20
_h[GLOWSTONE] = 8
_h[QUARTZ_ORE] = 35
_h[END_STONE] = 30
_h[OBSIDIAN] = 180
for _b in ALL_CROP_BLOCKS + (NETHER_PORTAL, END_PORTAL):
    _h[_b] = 0
for _b in LOG_VARIANTS:
    _h[_b] = 20
for _b in PLANK_VARIANTS:
    _h[_b] = 15
HARDNESS = tuple(_h)

# What a broken block gives you (AIR = nothing).
_d = list(range(NUM_BLOCKS))
for _b, _v in ((AIR, AIR), (GRASS, DIRT), (LEAVES, AIR), (BEDROCK, AIR),
               (WATER, AIR), (LAVA, AIR), (STONE, COBBLESTONE),
               (COAL, COAL_ITEM), (DIAMOND, DIAMOND_ITEM)):
    _d[_b] = _v
_d[FURNACE] = FURNACE
_d[FARMLAND] = DIRT
_d[CHEST] = CHEST
_d[OBSIDIAN] = OBSIDIAN
_d[QUARTZ_ORE] = QUARTZ_ITEM
_d[END_STONE] = END_STONE
for _b in ALL_CROP_BLOCKS + (NETHER_PORTAL, END_PORTAL, GLOWSTONE):
    _d[_b] = AIR
DROPS = tuple(_d)

# Right tool (0 pickaxe, 1 axe, 2 shovel) and the minimum tool tier
# (0 wood, 1 stone, 2 iron, 3 diamond) a block needs to drop anything.
_k = [-1] * NUM_BLOCKS
_n = [-1] * NUM_BLOCKS
for _b in (STONE, COBBLESTONE, COAL):
    _k[_b] = 0
    _n[_b] = 0
_k[IRON] = 0
_n[IRON] = 1
for _b in (GOLD, DIAMOND):
    _k[_b] = 0
    _n[_b] = 2
for _b in LOG_VARIANTS + PLANK_VARIANTS + (CRAFTING_TABLE, FURNACE):
    _k[_b] = 1
for _b in (GRASS, DIRT, SAND):
    _k[_b] = 2
_k[FARMLAND] = 2
_k[CHEST] = 1
_k[NETHERRACK] = 0
_k[QUARTZ_ORE] = 0
_n[QUARTZ_ORE] = 0
_k[END_STONE] = 0
_k[OBSIDIAN] = 0
_n[OBSIDIAN] = 3
BEST_KIND = tuple(_k)
NEED_TIER = tuple(_n)
TIER_SPEED = (2, 4, 6, 8, 12)
HARVEST_LEVEL = (0, 1, 2, 3, 0)
TOOL_DURABILITY = (59, 131, 250, 1561, 32)
FOOD = {APPLE: 4, BREAD: 5, COOKED_EGG: 4,
        CARROT: 3, POTATO: 2,
        RAW_BEEF: 3, COOKED_BEEF: 8, RAW_PORK: 3,
        COOKED_PORK: 8, RAW_CHICKEN: 2, COOKED_CHICKEN: 6,
        RAW_MUTTON: 2, COOKED_MUTTON: 6}

def tool_kind(item):
    import core.block_rules as block_rules
    return block_rules.tool_kind(item)


def tool_tier(item):
    import core.block_rules as block_rules
    return block_rules.tool_tier(item)


def tool_item(kind, tier):
    import core.block_rules as block_rules
    return block_rules.tool_item(kind, tier)


def is_block(item):
    import core.block_rules as block_rules
    return block_rules.is_block(item)


def is_crop(block):
    import core.block_rules as block_rules
    return block_rules.is_crop(block)


def armor_slot(item):
    import core.block_rules as block_rules
    return block_rules.armor_slot(item)


def armor_material(item):
    import core.block_rules as block_rules
    return block_rules.armor_material(item)


def armor_points(item):
    import core.block_rules as block_rules
    return block_rules.armor_points(item)


def tool_max_durability(item):
    import core.block_rules as block_rules
    return block_rules.tool_max_durability(item)


def tool_attack_damage(item):
    import core.block_rules as block_rules
    return block_rules.tool_attack_damage(item)


def can_harvest(block, tool):
    import core.block_rules as block_rules
    return block_rules.can_harvest(block, tool)


def mine_frames(block, tool):
    import core.block_rules as block_rules
    return block_rules.mine_frames(block, tool)


def drops_for(block, tool, x, y):
    import core.block_rules as block_rules
    return block_rules.drops_for(block, tool, x, y)


def color(block_id):
    import core.block_rules as block_rules
    return block_rules.color(block_id)


def edge_color(block_id):
    import core.block_rules as block_rules
    return block_rules.edge_color(block_id)


def is_solid(block_id):
    import core.block_rules as block_rules
    return block_rules.is_solid(block_id)


def is_fluid(block_id):
    import core.block_rules as block_rules
    return block_rules.is_fluid(block_id)
