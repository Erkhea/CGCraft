from core.blocks import LOG_VARIANTS, PLANK_VARIANTS, CRAFTING_TABLE, STICK
from core.blocks import FURNACE, CHEST, COBBLESTONE, IRON_INGOT, GOLD_INGOT
from core.blocks import DIAMOND_ITEM
from core.blocks import ARMOR_SLOT_ITEMS, LEATHER, tool_item
from core.blocks import WHEAT_ITEM, BREAD
from core.blocks import BUCKET


class Recipe:
    def __init__(self, width, height, pattern, output, amount,
                 quantities=None):
        self.width = width
        self.height = height
        self.pattern = pattern
        self.output = output
        self.amount = amount
        self.quantities = quantities
        need = 0
        for row in pattern:
            for cell in row:
                if cell is not None:
                    need += 1
        self.need = need


RECIPES = []
for i in range(len(LOG_VARIANTS)):
    RECIPES.append(Recipe(1, 1, (((LOG_VARIANTS[i],),),),
                          PLANK_VARIANTS[i], 4))

_P = tuple(PLANK_VARIANTS)
_S = (STICK,)
_I = (IRON_INGOT,)
RECIPES.append(Recipe(1, 2, ((_P,), (_P,)), STICK, 4))
RECIPES.append(Recipe(2, 2, ((_P, _P), (_P, _P)), CRAFTING_TABLE, 1))
RECIPES.append(Recipe(3, 3, ((_P, _P, _P), (_P, None, _P),
                             (_P, _P, _P)), CHEST, 1))
RECIPES.append(Recipe(3, 2, ((_I, None, _I), (None, _I, None)),
                      BUCKET, 1))
_C = (COBBLESTONE,)
RECIPES.append(Recipe(3, 3, ((_C, _C, _C), (_C, None, _C),
                             (_C, _C, _C)), FURNACE, 1))
RECIPES.append(Recipe(3, 1, (( (WHEAT_ITEM,), (WHEAT_ITEM,),
                               (WHEAT_ITEM,) ),), BREAD, 1))

# Tools use the same material progression for all five tool kinds.
_MATERIALS = (_P, _C, _I, (DIAMOND_ITEM,), (GOLD_INGOT,))
for t in range(len(_MATERIALS)):
    m = _MATERIALS[t]
    RECIPES.append(Recipe(3, 3, ((m, m, m), (None, _S, None),
                                 (None, _S, None)), tool_item(0, t), 1))
    RECIPES.append(Recipe(2, 3, ((m, m), (m, _S), (None, _S)),
                          tool_item(1, t), 1))
    RECIPES.append(Recipe(2, 3, ((m, m), (_S, m), (_S, None)),
                          tool_item(1, t), 1))
    RECIPES.append(Recipe(1, 3, ((m,), (_S,), (_S,)), tool_item(2, t), 1))
    RECIPES.append(Recipe(1, 3, ((m,), (m,), (_S,)), tool_item(3, t), 1))
    RECIPES.append(Recipe(2, 3, ((m, m), (None, _S), (None, _S)),
                          tool_item(4, t), 1))

_ARMOR_MATERIALS = ((LEATHER,), _I, (GOLD_INGOT,), (DIAMOND_ITEM,))
_ARMOR_PATTERNS = (
    (((0, 0), (1, 0), (2, 0)), ((0, 1), (2, 1))),
    (((0, 0), (2, 0)), ((0, 1), (1, 1), (2, 1)),
     ((0, 2), (1, 2), (2, 2))),
    (((0, 0), (1, 0), (2, 0)), ((0, 1), (2, 1)),
     ((0, 2), (2, 2))),
    (((0, 0), (2, 0)), ((0, 1), (2, 1)))
)
_ARMOR_SIZES = ((3, 2), (3, 3), (3, 3), (3, 2))
for material in range(4):
    mat = _ARMOR_MATERIALS[material]
    for slot in range(4):
        width, height = _ARMOR_SIZES[slot]
        pattern_cells = tuple(point for row in _ARMOR_PATTERNS[slot]
                              for point in row)
        rows = tuple(tuple(mat if (x, y) in pattern_cells else None
                           for x in range(width))
                     for y in range(height))
        RECIPES.append(Recipe(width, height,
                              rows, ARMOR_SLOT_ITEMS[slot][material], 1))

def match(grid, width, counts=None):
    # grid is a flat list laid out row by row with `width` cells per row.
    have = 0
    for i in range(width * width):
        if grid[i] is not None:
            have += 1
    if have == 0:
        return None
    for recipe in RECIPES:
        if recipe.need != have:
            continue
        if recipe.width > width or recipe.height > width:
            continue
        for oy in range(width - recipe.height + 1):
            for ox in range(width - recipe.width + 1):
                valid = True
                for y in range(width):
                    for x in range(width):
                        item = grid[y * width + x]
                        index = y * width + x
                        rx = x - ox
                        ry = y - oy
                        if rx >= 0 and rx < recipe.width:
                            if ry >= 0 and ry < recipe.height:
                                choices = recipe.pattern[ry][rx]
                                if choices is None:
                                    if item is not None:
                                        valid = False
                                else:
                                    quantity = 1
                                    if recipe.quantities is not None:
                                        quantity = recipe.quantities[ry][rx]
                                    count = 1
                                    if counts is not None:
                                        count = counts[index]
                                    if item not in choices or count < quantity:
                                        valid = False
                            elif item is not None:
                                valid = False
                        elif item is not None:
                            valid = False
                        if not valid:
                            break
                    if not valid:
                        break
                if valid:
                    return recipe, ox, oy
    return None
