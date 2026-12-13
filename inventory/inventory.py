from core.blocks import AIR, ARMOR_SLOT_ITEMS, INVENTORY_SLOTS
from inventory.crafting import CraftingGrid
from inventory.items import stack_limit

ARMOR_OFFSET = INVENTORY_SLOTS


def armor_slot(item):
    from core.blocks import armor_slot as find_armor_slot
    return find_armor_slot(item)


class Inventory:
    def __init__(self):
        self.items = [None] * INVENTORY_SLOTS  # type: list
        self.counts = [0] * INVENTORY_SLOTS
        self.damages = [0] * INVENTORY_SLOTS
        self.equipment = [None] * len(ARMOR_SLOT_ITEMS)
        self.crafting_2x2 = CraftingGrid(2)
        self.crafting_3x3 = CraftingGrid(3)
        self.selected = 0
        self.last_changed = []
        self.is_open = False
        self.screen_mode = "inventory"
        self.cursor = 0
        self.held_item = None
        self.held_count = 0
        self.held_damage = 0
        self.last_screen_key = None
        self.furnace_pos = (0, 0)  # type: tuple
        self.chest_pos = (0, 0)  # type: tuple
        self.trader_pos = None
        self.trader = None

    def open_screen(self, key=None, mode="inventory"):
        self.is_open = True
        self.screen_mode = mode
        self.cursor = 0
        self.last_screen_key = key

    def handle_screen_key(self, key):
        from inventory.inventory_controls import handle_screen_key
        return handle_screen_key(self, key)

    def can_give(self, item, amount=1):
        if item is None or item == AIR or amount <= 0:
            return True
        limit = stack_limit(item)
        room = 0
        for i in range(INVENTORY_SLOTS):
            if self.items[i] == item:
                room += limit - self.counts[i]
            elif self.items[i] is None or self.counts[i] <= 0:
                room += limit
            if room >= amount:
                return True
        return False

    def give(self, item, amount=1):
        return self.give_many(((item, amount),))

    def give_many(self, drops):
        self.last_changed = []
        items = list(self.items)
        counts = list(self.counts)
        changed = []
        for item, amount in drops:
            if item is None or item == AIR or amount <= 0:
                continue
            limit = stack_limit(item)
            remaining = amount
            for i in range(INVENTORY_SLOTS):
                if items[i] == item and counts[i] < limit:
                    added = min(remaining, limit - counts[i])
                    counts[i] += added
                    remaining -= added
                    if i not in changed:
                        changed.append(i)
                    if remaining == 0:
                        break
            for i in range(INVENTORY_SLOTS):
                if remaining <= 0:
                    break
                if items[i] is None or counts[i] <= 0:
                    added = min(remaining, limit)
                    items[i] = item
                    counts[i] = added
                    remaining -= added
                    if i not in changed:
                        changed.append(i)
            if remaining > 0:
                return False
        self.items[:] = items
        self.counts[:] = counts
        for i in range(INVENTORY_SLOTS):
            if items[i] is None:
                self.damages[i] = 0
        self.last_changed = changed
        return True
