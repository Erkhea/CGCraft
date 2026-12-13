from core.blocks import AIR, GRASS, DIRT, STONE, WOOD, LEAVES, BEDROCK, SAND
from core.blocks import WATER, COAL, IRON, GOLD, DIAMOND, LAVA, COBBLESTONE
from core.blocks import LOG_VARIANTS, PLANK_VARIANTS, CRAFTING_TABLE, STICK
from core.blocks import COAL_ITEM, DIAMOND_ITEM, IRON_INGOT, GOLD_INGOT, APPLE
from core.blocks import ARMOR_ITEMS, ARMOR_SLOT_ITEMS, TOOL_IDS
from core.blocks import tool_kind, tool_item
from core.blocks import LEATHER, RAW_BEEF, COOKED_BEEF, RAW_PORK, COOKED_PORK
from core.blocks import RAW_CHICKEN, COOKED_CHICKEN, RAW_MUTTON, COOKED_MUTTON
from core.blocks import FEATHER, WOOL, STRING, BONE, ARROW, FURNACE
from core.blocks import ROTTEN_FLESH
from core.blocks import SEEDS, WHEAT_ITEM, BREAD, EGG, COOKED_EGG
from core.blocks import CARROT, POTATO
from core.blocks import EMERALD, DRAGON_EGG, ENDER_PEARL, QUARTZ_ITEM
from core.blocks import FARMLAND, WHEAT_BLOCKS, CHEST, NETHERRACK, GLOWSTONE
from core.blocks import QUARTZ_ORE, END_STONE, OBSIDIAN, NETHER_PORTAL, END_PORTAL
from core.blocks import BUCKET, WATER_BUCKET, LAVA_BUCKET

MAX_STACK = 64

ITEM_NAMES = {
    AIR: "Air", GRASS: "Grass", DIRT: "Dirt", STONE: "Stone",
    WOOD: "Oak Log", LEAVES: "Leaves", BEDROCK: "Bedrock", SAND: "Sand",
    WATER: "Water", COAL: "Coal Ore", IRON: "Iron Ore", GOLD: "Gold Ore",
    DIAMOND: "Diamond Ore", LAVA: "Lava", CRAFTING_TABLE: "Crafting Table",
    FURNACE: "Furnace", COBBLESTONE: "Cobblestone", STICK: "Stick",
    COAL_ITEM: "Coal",
    DIAMOND_ITEM: "Diamond", IRON_INGOT: "Iron Ingot",
    GOLD_INGOT: "Gold Ingot", APPLE: "Apple", LEATHER: "Leather",
    RAW_BEEF: "Raw Beef", COOKED_BEEF: "Cooked Beef",
    RAW_PORK: "Raw Pork", COOKED_PORK: "Cooked Pork",
    RAW_CHICKEN: "Raw Chicken", COOKED_CHICKEN: "Cooked Chicken",
    RAW_MUTTON: "Raw Mutton", COOKED_MUTTON: "Cooked Mutton",
    FEATHER: "Feather", WOOL: "Wool", STRING: "String",
    BONE: "Bone", ARROW: "Arrow", ROTTEN_FLESH: "Rotten Flesh",
    FARMLAND: "Farmland", CHEST: "Chest", NETHERRACK: "Netherrack",
    GLOWSTONE: "Glowstone", QUARTZ_ORE: "Nether Quartz Ore",
    END_STONE: "End Stone", OBSIDIAN: "Obsidian",
    NETHER_PORTAL: "Nether Portal", END_PORTAL: "End Portal",
    SEEDS: "Wheat Seeds", WHEAT_ITEM: "Wheat", BREAD: "Bread",
    EGG: "Egg", COOKED_EGG: "Cooked Egg", CARROT: "Carrot",
    POTATO: "Potato", EMERALD: "Emerald",
    DRAGON_EGG: "Dragon Egg", ENDER_PEARL: "Ender Pearl",
    QUARTZ_ITEM: "Nether Quartz",
    BUCKET: "Bucket", WATER_BUCKET: "Water Bucket", LAVA_BUCKET: "Lava Bucket"
}
for _stage in range(len(WHEAT_BLOCKS)):
    ITEM_NAMES[WHEAT_BLOCKS[_stage]] = "Wheat Crop"

_LOG_NAMES = ("Oak Log", "Spruce Log", "Birch Log", "Jungle Log",
              "Acacia Log", "Dark Oak Log")
_PLANK_NAMES = ("Oak Planks", "Spruce Planks", "Birch Planks",
                "Jungle Planks", "Acacia Planks", "Dark Oak Planks")
for i in range(len(LOG_VARIANTS)):
    ITEM_NAMES[LOG_VARIANTS[i]] = _LOG_NAMES[i]
    ITEM_NAMES[PLANK_VARIANTS[i]] = _PLANK_NAMES[i]

_TIERS = ("Wooden", "Stone", "Iron", "Diamond", "Gold")
_KINDS = ("Pickaxe", "Axe", "Shovel", "Sword", "Hoe")
for _k in range(len(TOOL_IDS)):
    for _t in range(len(_TIERS)):
        ITEM_NAMES[tool_item(_k, _t)] = _TIERS[_t] + " " + _KINDS[_k]

_ARMOR_NAMES = ("Helmet", "Chestplate", "Leggings", "Boots")
_ARMOR_MATERIALS = ("Leather", "Iron", "Gold", "Diamond")
for _slot in range(4):
    for _material in range(4):
        ITEM_NAMES[ARMOR_SLOT_ITEMS[_slot][_material]] = (
            _ARMOR_MATERIALS[_material] + " " + _ARMOR_NAMES[_slot])

# 'h' = tool head (tier colour), 's' = stick handle, '#' = item colour
TOOL_ICONS = (
    ("..HHHH..", ".HHhdHH.", "Hh....hH", "..h..h..",
     "....s...", "...tD...", "..tD....", ".tD....."),
    ("..HHH...", ".HHhd...", "HHhdd...", "HHh.....",
     ".h..s...", "...tD...", "..tD....", ".tD....."),
    ("...HH...", "..HHh...", ".Hhhd...", "..hdd...",
     "...s....", "...tD...", "..tD....", ".tD....."),
    ("....H...", "...HHh..", "...hhd..", "..Hh....",
     "..HHHH..", "...s....", "...tD...", "...D...."),
    (".HHH....", "HHhd....", ".h......", "..h.....",
     "...s....", "...tD...", "..tD....", ".tD.....")
)
TOOL_COLORS = ((160, 120, 70), (130, 130, 130),
               (222, 222, 226), (78, 238, 230), (250, 214, 40))
HANDLE = (150, 108, 58)

ITEM_ICONS = {
    STICK: (".......#", "......##", ".....##.", "....##..",
            "...##...", "..##....", ".##.....", "##......"),
    COAL_ITEM: ("........", "...##...", "..####..", ".######.",
                ".######.", "..####..", "...##...", "........"),
    DIAMOND_ITEM: ("...##...", "..####..", ".######.", "########",
                   "########", ".######.", "..####..", "...##..."),
    IRON_INGOT: ("........", "........", "..#####.", ".#######",
                 "########", ".#######", "........", "........"),
    GOLD_INGOT: ("........", "........", "..#####.", ".#######",
                 "########", ".#######", "........", "........"),
    APPLE: (".....#..", "..####..", ".######.", ".######.",
            ".######.", "..####..", "...##...", "........"),
    LEATHER: ("........", ".######.", "########", "########",
              "########", ".######.", "..####..", "........"),
    RAW_BEEF: ("........", "..####..", ".######.", "########",
               "########", ".######.", "..####..", "........"),
    COOKED_BEEF: ("........", "..####..", ".######.", "########",
                  "########", ".######.", "..####..", "........"),
    RAW_PORK: ("........", "...##...", ".######.", "########",
               "########", ".######.", "..####..", "........"),
    COOKED_PORK: ("........", "...##...", ".######.", "########",
                  "########", ".######.", "..####..", "........"),
    RAW_CHICKEN: ("........", "...##...", "..####..", ".######.",
                  ".######.", "..####..", "...##...", "........"),
    COOKED_CHICKEN: ("........", "...##...", "..####..", ".######.",
                      ".######.", "..####..", "...##...", "........"),
    RAW_MUTTON: ("........", "..####..", ".######.", "########",
                 "########", ".######.", "..####..", "........"),
    COOKED_MUTTON: ("........", "..####..", ".######.", "########",
                    "########", ".######.", "..####..", "........"),
    FEATHER: ("...##...", "..####..", "...##...", "...##...",
              "...##...", "..##....", ".##.....", "##......"),
    WOOL: ("........", ".######.", "########", "########",
           "########", "########", ".######.", "........"),
    STRING: ("........", "...##...", "..#..#..", "..#..#..",
             "...##...", "..#..#..", "..#..#..", "........"),
    BONE: ("..##....", "..##....", "..##....", "..##....",
           "..##....", "..##....", ".####...", "........"),
    ARROW: ("...#....", "..##....", ".###....", "...#....",
            "...#....", "...#....", "...#....", "...#...."),
    ROTTEN_FLESH: ("........", ".######.", "########", "########",
                    "########", ".######.", "..####..", "........"),
    SEEDS: ("........", "...#....", "..#.#...", "...#....",
            "....#...", "..#.#...", ".#...#..", "........"),
    WHEAT_ITEM: ("........", ".#..#...", ".#..##..", ".##..#..",
                 "..#.#...", "..#.#...", "...#....", "........"),
    CARROT: ("........", "...##...", "..####..", "...##...", ".######.",
             "..####..", "...##...", "........"),
    POTATO: ("........", "..####..", ".######.", "########",
             "########", ".######.", "..####..", "........"),
    BREAD: ("........", "..####..", ".######.", "########",
            "########", ".######.", "..####..", "........"),
    EGG: ("........", "...##...", "..####..", ".######.",
          ".######.", "..####..", "...##...", "........"),
    COOKED_EGG: ("........", "...##...", "..####..", ".######.",
                 ".######.", "..####..", "...##...", "........"),
    EMERALD: ("...##...", "..####..", ".######.", "########",
              "########", ".######.", "..####..", "...##..."),
    DRAGON_EGG: ("........", "...##...", "..####..", ".######.",
                 "########", ".######.", "..####..", "........"),
    ENDER_PEARL: ("........", "...##...", "..####..", ".######.",
                  ".######.", "..####..", "...##...", "........"),
    QUARTZ_ITEM: ("........", "..####..", ".######.", "########",
                  "########", ".######.", "..####..", "........"),
    BUCKET: ("..####..", ".#....#.", ".#....#.", ".#....#.",
             ".######.", "........", "........", "........"),
    WATER_BUCKET: ("..####..", ".#....#.", ".#....#.", ".#....#.",
                    ".######.", "........", "........", "........"),
    LAVA_BUCKET: ("..####..", ".#....#.", ".#....#.", ".#....#.",
                   ".######.", "........", "........", "........")
}
ITEM_ICON_COLORS = {
    STICK: (222, 184, 122),
    COAL_ITEM: (34, 34, 38),
    DIAMOND_ITEM: (78, 238, 230),
    IRON_INGOT: (222, 222, 226),
    GOLD_INGOT: (250, 214, 40),
    APPLE: (214, 38, 38), LEATHER: (137, 87, 50),
    RAW_BEEF: (188, 74, 65), COOKED_BEEF: (123, 75, 43),
    RAW_PORK: (219, 148, 151), COOKED_PORK: (142, 78, 54),
    RAW_CHICKEN: (224, 179, 150), COOKED_CHICKEN: (163, 112, 62),
    RAW_MUTTON: (184, 70, 64), COOKED_MUTTON: (130, 75, 45),
    FEATHER: (240, 240, 230), WOOL: (235, 230, 215),
    STRING: (220, 210, 180), BONE: (232, 224, 199),
    ARROW: (110, 82, 50), ROTTEN_FLESH: (92, 82, 68),
    SEEDS: (107, 133, 57), WHEAT_ITEM: (216, 184, 70),
    CARROT: (238, 126, 48), POTATO: (177, 143, 91),
    BREAD: (179, 128, 69), EGG: (238, 238, 215),
    COOKED_EGG: (220, 178, 74), EMERALD: (49, 205, 143),
    DRAGON_EGG: (36, 29, 49), ENDER_PEARL: (58, 34, 84),
    QUARTZ_ITEM: (238, 224, 214),
    BUCKET: (190, 195, 205), WATER_BUCKET: (65, 130, 225),
    LAVA_BUCKET: (240, 105, 35)
}


def item_name(item):
    return ITEM_NAMES.get(item, "Unknown Item")


def stack_limit(item):
    if item in ARMOR_ITEMS or tool_kind(item) >= 0:
        return 1
    if item in (BUCKET, WATER_BUCKET, LAVA_BUCKET):
        return 16
    return MAX_STACK
