import world.terrain as terrain
import world.world as world
from core.blocks import is_block, tool_max_durability
from inventory.items import stack_limit


def valid_drops(values):
    import persistence.save_format as save_format
    if not isinstance(values, tuple) or len(values) > 10000:
        return False
    for state in values:
        if not isinstance(state, tuple) or len(state) != 6:
            return False
        item, count, damage, x, y, age = state
        if (not save_format.item(item) or item is None
                or not save_format.integer(count, 1, stack_limit(item))
                or not save_format.integer(
                    damage, 0, tool_max_durability(item))
                or not save_format.integer(x, -10000000, 10000000)
                or not save_format.integer(
                    y, 0, terrain.WORLD_H * world.TILE_SIZE)
                or not save_format.integer(age, 0, 6000)):
            return False
    return True


def _fluids(values):
    import persistence.save_format as save_format
    if not isinstance(values, tuple) or len(values) > 100000:
        return False
    last = None
    for entry in values:
        if not isinstance(entry, tuple) or len(entry) != 3:
            return False
        x, y, strength = entry
        if (not save_format.integer(x, -1000000, 1000000)
                or not save_format.integer(y, 0, terrain.WORLD_H - 1)
                or not save_format.integer(strength, 0, 7)
                or (last is not None and (x, y) <= last)):
            return False
        last = (x, y)
    return True


def valid_dimensions(value):
    import persistence.save_format as save_format
    if not isinstance(value, tuple) or len(value) != 2:
        return False
    current, states = value
    if (not save_format.integer(current, 0, 2)
            or not isinstance(states, tuple) or len(states) > 3):
        return False
    previous = -1
    found_current = False
    for entry in states:
        if not isinstance(entry, tuple) or len(entry) != 8:
            return False
        (dimension, _, edits, furnaces, crops, clock, chests,
         fluids) = entry
        if (not save_format.integer(dimension, 0, 2)
                or dimension <= previous or not isinstance(edits, tuple)
                or len(edits) > 100000):
            return False
        last_x = None
        for edit in edits:
            if not isinstance(edit, tuple) or len(edit) != 2:
                return False
            x, changes = edit
            if (not save_format.integer(x, -1000000, 1000000)
                    or last_x is not None and x <= last_x
                    or not isinstance(changes, tuple)
                    or len(changes) > terrain.WORLD_H):
                return False
            last_y = -1
            for change in changes:
                if (not isinstance(change, tuple) or len(change) != 2
                        or not save_format.integer(
                            change[0], 0, terrain.WORLD_H - 1)
                        or change[0] <= last_y or not is_block(change[1])):
                    return False
                last_y = change[0]
            last_x = x
        if (not save_format._furnaces(furnaces)
                or not save_format._crops(crops)
                or not save_format.integer(clock, 0, 19)
                or not save_format._chests(chests)
                or not _fluids(fluids)):
            return False
        if dimension == current:
            found_current = True
        previous = dimension
    return found_current
