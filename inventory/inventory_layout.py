from core.blocks import ARMOR_SLOT_ITEMS, INVENTORY_SLOTS


def _build_layout(mode):
    slots = []
    for i in range(INVENTORY_SLOTS):
        if i < 3:
            x, y, w, h = 132 + i * 48, 80, 44, 22
        else:
            offset = i - 3
            x, y, w, h = 10 + offset % 9 * 40, 109 + offset // 9 * 21, 38, 19
        slots.append(("item", i, x, y, w, h))
    if mode == "table":
        for i in range(9):
            x = 225 + i % 3 * 21
            y = 16 + i // 3 * 21
            slots.append(("grid", i, x, y, 19, 19))
        slots.append(("output", 0, 306, 38, 24, 22))
    elif mode == "furnace":
        slots.extend((("furnace_input", 0, 232, 29, 24, 22),
                      ("furnace_fuel", 1, 232, 73, 24, 22),
                      ("furnace_output", 2, 306, 51, 24, 22)))
    elif mode == "chest":
        for i in range(len(ARMOR_SLOT_ITEMS)):
            slots.append(("armor", i, 15, 17 + i * 14, 22, 12))
        for i in range(9):
            x = 225 + i % 3 * 24
            y = 16 + i // 3 * 22
            slots.append(("chest", i, x, y, 21, 20))
    elif mode == "trade":
        for i in range(len(ARMOR_SLOT_ITEMS)):
            slots.append(("armor", i, 15, 17 + i * 14, 22, 12))
        for i in range(3):
            slots.append(("trade_offer", i, 226 + i * 31, 24, 27, 24))
    else:
        for i in range(4):
            x = 248 + i % 2 * 21
            y = 24 + i // 2 * 21
            slots.append(("grid", i, x, y, 19, 19))
        for i in range(len(ARMOR_SLOT_ITEMS)):
            slots.append(("armor", i, 15, 17 + i * 14, 22, 12))
        slots.append(("output", 0, 306, 35, 24, 22))
    return slots


_LAYOUTS = {
    "inventory": _build_layout("inventory"),
    "table": _build_layout("table"),
    "furnace": _build_layout("furnace"),
    "chest": _build_layout("chest"),
    "trade": _build_layout("trade")
}


def layout(mode):
    return _LAYOUTS.get(mode, _LAYOUTS["inventory"])


def _entry(mode, cursor):
    slots = layout(mode)
    if cursor < 0:
        return slots[0]
    if cursor >= len(slots):
        return slots[-1]
    return slots[cursor]


def _move_cursor(inventory, mode, dx, dy):
    old = inventory.cursor
    slots = layout(mode)
    if inventory.cursor < 0 or inventory.cursor >= len(slots):
        inventory.cursor = 0
        return old, inventory.cursor
    current = slots[inventory.cursor]
    cx = current[2] + current[4] // 2
    cy = current[3] + current[5] // 2
    best = -1
    best_score = None
    for i in range(len(slots)):
        if i == inventory.cursor:
            continue
        other = slots[i]
        vx = other[2] + other[4] // 2 - cx
        vy = other[3] + other[5] // 2 - cy
        primary = vx * dx + vy * dy
        if primary <= 0:
            continue
        cross = abs(vx * dy - vy * dx)
        score = primary * primary + cross * cross
        if best_score is None or score < best_score:
            best_score = score
            best = i
    if best >= 0:
        inventory.cursor = best
    return old, inventory.cursor
