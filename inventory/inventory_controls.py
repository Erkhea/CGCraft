from core.blocks import ARMOR_SLOT_ITEMS, INVENTORY_SLOTS, armor_slot
from inventory.items import stack_limit
from core.controls import KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_OK, KEY_EXE
from core.controls import KEY_TOOLS, KEY_PREV_ITEM, KEY_NEXT_ITEM
from core.blocks import INVENTORY_SLOTS as ITEM_SLOT_COUNT
from inventory.inventory_layout import _entry, _move_cursor

OUTPUT_NORMAL = 38
OUTPUT_TABLE = 39


def _read(inventory, mode, cursor):
    entry = _entry(mode, cursor)
    kind, index = entry[0], entry[1]
    if kind == "item":
        return (inventory.items[index], inventory.counts[index], kind, index,
                inventory.damages[index])
    if kind == "grid":
        grid = inventory.crafting_3x3 if mode == "table" else inventory.crafting_2x2
        return (grid.items[index], grid.counts[index], kind, index,
                grid.damages[index])
    if kind == "armor":
        item = inventory.equipment[index]
        return item, 1 if item is not None else 0, kind, index, 0
    if kind.startswith("furnace_"):
        from world.world import furnace_at
        state = furnace_at(inventory.furnace_pos[0],
                           inventory.furnace_pos[1])
        offset = (0, 2, 4)[index]
        if state is not None:
            return state[offset], state[offset + 1], kind, index, 0
        return None, 0, kind, index, 0
    if kind == "trade_offer":
        from inventory.trading import offer
        value = offer(index)
        return value[2], value[3], kind, index, 0
    if kind == "chest":
        from world.world import chest_at
        state = chest_at(inventory.chest_pos[0], inventory.chest_pos[1])
        offset = index * 3
        if state is not None:
            return (state[offset], state[offset + 1], kind, index,
                    state[offset + 2])
        return None, 0, kind, index, 0
    return None, 0, kind, index, 0


def _write(inventory, mode, kind, index, item, count, damage=0):
    if kind == "item":
        inventory.items[index] = item if count > 0 else None
        inventory.counts[index] = count
        inventory.damages[index] = damage if count > 0 else 0
        return index
    if kind == "grid":
        grid = inventory.crafting_3x3 if mode == "table" else inventory.crafting_2x2
        grid.items[index] = item if count > 0 else None
        grid.counts[index] = count
        grid.damages[index] = damage if count > 0 else 0
        grid.invalidate()
        return INVENTORY_SLOTS + index
    if kind == "armor":
        inventory.equipment[index] = item if count > 0 else None
        return (30 if mode == "chest" else 34) + index
    if kind.startswith("furnace_"):
        from world.world import furnace_at
        state = furnace_at(inventory.furnace_pos[0],
                           inventory.furnace_pos[1])
        if state is not None:
            offset = (0, 2, 4)[index]
            old_item = state[offset]
            state[offset] = item if count > 0 else None
            state[offset + 1] = count
            if kind == "furnace_input" and old_item != state[offset]:
                state[6] = 0
            return ITEM_SLOT_COUNT + index
    if kind == "chest":
        from world.world import chest_at
        state = chest_at(inventory.chest_pos[0], inventory.chest_pos[1])
        if state is not None:
            offset = index * 3
            state[offset] = item if count > 0 else None
            state[offset + 1] = count
            state[offset + 2] = damage if count > 0 else 0
            return 34 + index
    if kind == "trade_offer":
        return -1
    return -1


def _pickup(inventory, mode, kind, index, key):
    item, count, kind, index, damage = _read(
        inventory, mode, inventory.cursor)
    if item is None or count <= 0 or kind == "trade_offer":
        return []
    amount = count
    if key == KEY_PREV_ITEM:
        amount = (count + 1) // 2
    elif key == KEY_NEXT_ITEM:
        amount = 1
    _write(inventory, mode, kind, index, item, count - amount)
    inventory.held_item = item
    inventory.held_count = amount
    inventory.held_damage = damage
    return [_write_index(mode, kind, index)]


def _write_index(mode, kind, index):
    if kind == "item":
        return index
    if kind == "grid":
        return INVENTORY_SLOTS + index
    if kind == "armor":
        return (30 if mode == "chest" else 34) + index
    if kind.startswith("furnace_"):
        return ITEM_SLOT_COUNT + index
    if kind == "chest":
        return 34 + index
    if kind == "trade_offer":
        return 34 + index
    if kind == "output":
        return OUTPUT_TABLE if mode == "table" else OUTPUT_NORMAL
    return -1


def _can_place(kind, index, item, count):
    if kind == "furnace_input":
        import inventory.smelting as smelting
        return item in smelting.SMELTING_RECIPES
    if kind == "furnace_fuel":
        import inventory.smelting as smelting
        return smelting.fuel_ticks(item) > 0
    if kind == "furnace_output":
        return False
    if kind == "trade_offer":
        return False
    if kind != "armor":
        return True
    return (index >= 0 and index < len(ARMOR_SLOT_ITEMS)
            and armor_slot(item) == index and count == 1)


def _place(inventory, mode, key):
    item, count, kind, index, damage = _read(
        inventory, mode, inventory.cursor)
    held = inventory.held_item
    held_count = inventory.held_count
    if held is None or held_count <= 0 or kind == "output":
        return []
    if not _can_place(kind, index, held, held_count):
        return []
    limit = 1 if kind == "armor" else stack_limit(held)
    if item is None:
        amount = held_count
        if key == KEY_PREV_ITEM:
            amount = (held_count + 1) // 2
        elif key == KEY_NEXT_ITEM:
            amount = 1
        amount = min(amount, limit)
        _write(inventory, mode, kind, index, held, amount,
               inventory.held_damage)
        inventory.held_count -= amount
        if inventory.held_count <= 0:
            inventory.held_item = None
            inventory.held_count = 0
            inventory.held_damage = 0
        return [_write_index(mode, kind, index)]
    if item == held and count < limit:
        amount = held_count
        if key == KEY_PREV_ITEM:
            amount = (held_count + 1) // 2
        elif key == KEY_NEXT_ITEM:
            amount = 1
        amount = min(amount, limit - count)
        _write(inventory, mode, kind, index, item, count + amount, damage)
        inventory.held_count -= amount
        if inventory.held_count <= 0:
            inventory.held_item = None
            inventory.held_count = 0
            inventory.held_damage = 0
        return [_write_index(mode, kind, index)]
    if key == KEY_OK and _can_place(kind, index, held, held_count):
        if held_count <= limit and count <= stack_limit(item):
            _write(inventory, mode, kind, index, held, held_count,
                   inventory.held_damage)
            inventory.held_item = item
            inventory.held_count = count
            inventory.held_damage = damage
            return [_write_index(mode, kind, index)]
    return []


def _craft(inventory, mode):
    grid = inventory.crafting_3x3 if mode == "table" else inventory.crafting_2x2
    success, grid_changed, inventory_changed = grid.craft(inventory)
    if not success:
        return []
    changed = list(inventory_changed)
    for index in grid_changed:
        changed.append(INVENTORY_SLOTS + index)
    changed.append(OUTPUT_TABLE if mode == "table" else OUTPUT_NORMAL)
    return changed


def handle_screen_key(inventory, key):
    mode = inventory.screen_mode
    fresh = key != inventory.last_screen_key
    inventory.last_screen_key = key
    if not fresh:
        return False, [], False
    if key == KEY_TOOLS:
        if inventory.held_item is not None:
            if not inventory.give(inventory.held_item, inventory.held_count):
                return False, [], False
            changed = list(inventory.last_changed)
            if inventory.held_damage and changed:
                inventory.damages[changed[0]] = inventory.held_damage
            inventory.held_item = None
            inventory.held_count = 0
            inventory.is_open = False
            return True, changed, True
        inventory.is_open = False
        return True, [], False
    if key == KEY_UP:
        old, new = _move_cursor(inventory, mode, 0, -1)
        return False, [old, new], False
    if key == KEY_DOWN:
        old, new = _move_cursor(inventory, mode, 0, 1)
        return False, [old, new], False
    if key == KEY_LEFT:
        old, new = _move_cursor(inventory, mode, -1, 0)
        return False, [old, new], False
    if key == KEY_RIGHT:
        old, new = _move_cursor(inventory, mode, 1, 0)
        return False, [old, new], False
    if key == KEY_EXE:
        entry = _entry(mode, inventory.cursor)
        if entry[0] == "output":
            return False, _craft(inventory, mode), False
        if entry[0] == "trade_offer":
            from inventory.trading import purchase
            changed = purchase(inventory, inventory.trader, entry[1])
            if changed:
                changed.append(inventory.cursor)
                return False, changed, True
        return False, [], False
    if key == KEY_OK:
        entry = _entry(mode, inventory.cursor)
        if inventory.held_item is None:
            changed = _pickup(inventory, mode, entry[0], entry[1], key)
        else:
            changed = _place(inventory, mode, key)
        if entry[0] == "grid":
            changed.append(OUTPUT_TABLE if mode == "table" else OUTPUT_NORMAL)
        return False, changed, True
    if key == KEY_PREV_ITEM or key == KEY_NEXT_ITEM:
        entry = _entry(mode, inventory.cursor)
        if inventory.held_item is None:
            changed = _pickup(inventory, mode, entry[0], entry[1], key)
        else:
            changed = _place(inventory, mode, key)
        if entry[0] == "grid":
            changed.append(OUTPUT_TABLE if mode == "table" else OUTPUT_NORMAL)
        return False, changed, True
    return False, [], False
