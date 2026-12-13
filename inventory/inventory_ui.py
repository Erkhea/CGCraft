from casioplot import clear_screen, draw_string
from core.blocks import HOTBAR_SLOTS
from rendering.renderer import rect, frame, BLACK, EMPTY, SCREEN_WIDTH
from rendering.renderer import DRAW_OFFSET_X, DRAW_OFFSET_Y
from rendering.skins import SKIN_NAMES, draw_preview
from inventory.inventory_layout import layout
from rendering.icons import draw_item
from core.blocks import tool_kind, tool_max_durability

WIDTH = SCREEN_WIDTH
PANEL = (184, 184, 184)
PANEL_DARK = (112, 112, 112)
SLOT_INNER = (155, 155, 155)
SELECTED = (255, 222, 90)
HOTBAR_SELECTED = (75, 110, 150)
TEXT = (28, 31, 34)
HELD_PANEL = (67, 74, 70)


def _draw_item(item, count, x, y, show_count=True):
    if item is None or count <= 0:
        return
    draw_item(item, x, y)
    if show_count and count > 1:
        draw_string(x + 12 + DRAW_OFFSET_X, y + 6 + DRAW_OFFSET_Y,
                    str(count), BLACK, "small")


def _output(inventory):
    grid = (inventory.crafting_3x3 if inventory.screen_mode == "table"
            else inventory.crafting_2x2)
    found = grid.refresh()
    if found is None:
        return None, 0
    recipe = found[0]
    return recipe.output, recipe.amount


def _draw_slot(inventory, index):
    slots = layout(inventory.screen_mode)
    if index < 0 or index >= len(slots):
        return
    kind, slot, x, y, width, height = slots[index]
    item = None
    count = 0
    if kind == "item":
        item = inventory.items[slot]
        count = inventory.counts[slot]
    elif kind == "grid":
        grid = (inventory.crafting_3x3 if inventory.screen_mode == "table"
                else inventory.crafting_2x2)
        item = grid.items[slot]
        count = grid.counts[slot]
    elif kind == "armor":
        item = inventory.equipment[slot]
        count = 1 if item is not None else 0
    elif kind == "output":
        item, count = _output(inventory)
    elif kind.startswith("furnace_"):
        from world.world import furnace_at
        position = inventory.furnace_pos
        state = furnace_at(position[0], position[1])
        if state is not None:
            offset = (0, 2, 4)[slot]
            item, count = state[offset], state[offset + 1]
    elif kind == "chest":
        from world.world import chest_at
        position = inventory.chest_pos
        state = chest_at(position[0], position[1])
        if state is not None:
            offset = slot * 3
            item, count = state[offset], state[offset + 1]
    elif kind == "trade_offer":
        from inventory.trading import offer
        value = offer(slot)
        item, count = value[2], value[3]

    border = PANEL_DARK
    if index == inventory.cursor:
        border = SELECTED
    elif kind == "item" and slot < HOTBAR_SLOTS and slot == inventory.selected:
        border = HOTBAR_SELECTED
    frame(x, y, width, height, border,
          SLOT_INNER if item is None else EMPTY)
    if item is not None:
        _draw_item(item, count, x + 3, y + 3, width > 25)
        if width <= 25 and count > 1:
            draw_string(x + 3 + DRAW_OFFSET_X,
                        y + height - 6 + DRAW_OFFSET_Y,
                        str(count), BLACK, "small")
    if kind == "trade_offer":
        from inventory.trading import offer
        cost_item, cost_count = offer(slot)[:2]
        draw_item(cost_item, x + 3, y + height + 1)
        draw_string(x + 13 + DRAW_OFFSET_X, y + height + 3 + DRAW_OFFSET_Y,
                    str(cost_count), TEXT, "small")
    damage = 0
    if kind == "item":
        damage = inventory.damages[slot]
    elif kind == "grid":
        grid = (inventory.crafting_3x3 if inventory.screen_mode == "table"
                else inventory.crafting_2x2)
        damage = grid.damages[slot]
    elif kind == "chest":
        from world.world import chest_at
        position = inventory.chest_pos
        state = chest_at(position[0], position[1])
        if state is not None:
            damage = state[slot * 3 + 2]
    if item is not None and tool_kind(item) >= 0:
        maximum = tool_max_durability(item)
        bar_width = width - 6
        remaining = (maximum - damage) * bar_width // maximum
        rect(x + 3, y + height - 3, bar_width, 1, (120, 35, 35))
        if remaining > 0:
            rect(x + 3, y + height - 3, remaining, 1, (55, 180, 65))
    if kind == "armor":
        draw_string(40 + DRAW_OFFSET_X, y + 3 + DRAW_OFFSET_Y,
                    ("HELM", "CHEST", "LEGS", "BOOTS")[slot],
                    TEXT, "small")


def draw_carried(inventory):
    rect(132, 54, 90, 19, HELD_PANEL)
    draw_string(136 + DRAW_OFFSET_X, 58 + DRAW_OFFSET_Y,
                "HELD", (245, 245, 235), "small")
    if inventory.held_item is not None:
        _draw_item(inventory.held_item, inventory.held_count, 175, 58)
        if tool_kind(inventory.held_item) >= 0:
            maximum = tool_max_durability(inventory.held_item)
            remaining = (maximum - inventory.held_damage) * 24 // maximum
            rect(175, 75, 24, 1, (120, 35, 35))
            if remaining > 0:
                rect(175, 75, remaining, 1, (55, 180, 65))


def draw_inventory(inventory, skin_index):
    clear_screen()
    rect(0, 0, WIDTH, 192, PANEL)
    rect(0, 0, WIDTH, 3, PANEL_DARK)
    title = "TABLE CRAFT" if inventory.screen_mode == "table" else "INVENTORY"
    if inventory.screen_mode == "furnace":
        title = "FURNACE"
    elif inventory.screen_mode == "chest":
        title = "CHEST"
    elif inventory.screen_mode == "trade":
        title = "TRADING"
    draw_string(166 + DRAW_OFFSET_X, 5 + DRAW_OFFSET_Y, title, TEXT, "small")
    draw_string(7 + DRAW_OFFSET_X, 4 + DRAW_OFFSET_Y,
                "ARMOR", TEXT, "small")
    draw_preview(skin_index, 74, 10, 3)
    draw_string(107 + DRAW_OFFSET_X, 23 + DRAW_OFFSET_Y,
                SKIN_NAMES[skin_index], TEXT, "small")
    draw_string(77 + DRAW_OFFSET_X, 59 + DRAW_OFFSET_Y,
                "PLAYER", TEXT, "small")
    right_title = "3X3 GRID" if inventory.screen_mode == "table" else "2X2 GRID"
    if inventory.screen_mode == "furnace":
        right_title = "INPUT / FUEL / OUTPUT"
    elif inventory.screen_mode == "chest":
        right_title = "STORAGE"
    elif inventory.screen_mode == "trade":
        right_title = "TRADE OFFERS"
    draw_string(222 + DRAW_OFFSET_X, 5 + DRAW_OFFSET_Y,
                right_title, TEXT, "small")
    for i in range(len(layout(inventory.screen_mode))):
        _draw_slot(inventory, i)

    if inventory.screen_mode == "table":
        rect(291, 46, 10, 1, TEXT)
        rect(299, 43, 1, 7, TEXT)
        rect(298, 43, 3, 1, TEXT)
    elif inventory.screen_mode == "furnace":
        draw_string(260 + DRAW_OFFSET_X, 34 + DRAW_OFFSET_Y,
                    "INPUT", TEXT, "small")
        draw_string(260 + DRAW_OFFSET_X, 78 + DRAW_OFFSET_Y,
                    "FUEL", TEXT, "small")
        draw_string(306 + DRAW_OFFSET_X, 76 + DRAW_OFFSET_Y,
                    "OUT", TEXT, "small")
        draw_furnace_progress(inventory)
    elif inventory.screen_mode == "inventory":
        rect(291, 43, 10, 1, TEXT)
        rect(299, 40, 1, 7, TEXT)
        rect(298, 40, 3, 1, TEXT)
    elif inventory.screen_mode == "chest":
        draw_string(225 + DRAW_OFFSET_X, 72 + DRAW_OFFSET_Y,
                    "CHEST ITEMS", TEXT, "small")
    elif inventory.screen_mode == "trade":
        draw_string(225 + DRAW_OFFSET_X, 72 + DRAW_OFFSET_Y,
                    "SELECT AN OFFER", TEXT, "small")
    draw_string(10 + DRAW_OFFSET_X, 73 + DRAW_OFFSET_Y,
                "HOTBAR", TEXT, "small")
    draw_string(10 + DRAW_OFFSET_X, 101 + DRAW_OFFSET_Y,
                "MAIN INVENTORY (9 X 3)", TEXT, "small")
    draw_carried(inventory)
    help_text = "ARROWS MOVE  OK PICK/PLACE  EXE CRAFT  TOOLS CLOSE"
    if inventory.screen_mode == "furnace":
        help_text = "OK PICK/PLACE  TOOLS CLOSE"
    elif inventory.screen_mode == "chest":
        help_text = "OK PICK/PLACE  TOOLS CLOSE"
    elif inventory.screen_mode == "trade":
        help_text = "ARROWS SELECT  EXE TRADE  TOOLS CLOSE"
    draw_string(10 + DRAW_OFFSET_X, 179 + DRAW_OFFSET_Y,
                help_text, TEXT, "small")


def draw_furnace_progress(inventory):
    from world.world import furnace_at
    import inventory.smelting as smelting
    position = inventory.furnace_pos
    state = furnace_at(position[0], position[1])
    rect(260, 96, 48, 5, PANEL_DARK)
    if state is not None and state[8] > 0:
        width = state[6] * 46 // smelting.SMELT_TICKS
        rect(261, 97, width, 3, (236, 150, 45))


def draw_changed_slots(inventory, indices):
    for index in indices:
        _draw_slot(inventory, index)
