from core.blocks import WHEAT_ITEM, COAL_ITEM, EMERALD, BREAD

OFFERS = (
    (WHEAT_ITEM, 4, BREAD, 1),
    (COAL_ITEM, 8, EMERALD, 1),
    (EMERALD, 2, BREAD, 1)
)


def offer(index):
    return OFFERS[index]


def purchase(inventory, villager, index):
    if villager is None or villager.kind != 7:
        return []
    cost_item, cost_count, result_item, result_count = OFFERS[index]
    available = 0
    for i in range(len(inventory.items)):
        if inventory.items[i] == cost_item:
            available += inventory.counts[i]
    if available < cost_count:
        return []

    old_items = list(inventory.items)
    old_counts = list(inventory.counts)
    old_damages = list(inventory.damages)
    remaining = cost_count
    changed = []
    for i in range(len(inventory.items)):
        if inventory.items[i] != cost_item:
            continue
        used = min(remaining, inventory.counts[i])
        inventory.counts[i] -= used
        remaining -= used
        if inventory.counts[i] == 0:
            inventory.items[i] = None
            inventory.damages[i] = 0
        changed.append(i)
        if remaining == 0:
            break
    if not inventory.give(result_item, result_count):
        inventory.items[:] = old_items
        inventory.counts[:] = old_counts
        inventory.damages[:] = old_damages
        inventory.last_changed = []
        return []
    for i in inventory.last_changed:
        if i not in changed:
            changed.append(i)
    inventory.last_changed = changed
    return changed
