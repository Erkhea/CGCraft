import world.world as world
from core.blocks import AIR, WATER, LAVA, OBSIDIAN, COBBLESTONE

_levels = {}
_active = set()
_clock = 0


def reset():
    global _clock
    _levels.clear()
    _active.clear()
    _clock = 0


def remember_chunk(cx, columns):
    x0 = cx * world.CH
    for offset in range(len(columns)):
        column = columns[offset]
        x = x0 + offset
        for y in range(len(column)):
            block = column[y]
            if block == WATER or block == LAVA:
                _active.add((x, y))


def forget_chunk(cx):
    for pos in tuple(_active):
        if pos[0] // world.CH == cx:
            _active.discard(pos)


def block_changed(x, y, block):
    pos = (x, y)
    _levels.pop(pos, None)
    if block == WATER or block == LAVA:
        _active.add(pos)
    else:
        _active.discard(pos)


def saved():
    return tuple((x, y, _levels[(x, y)])
                 for x, y in sorted(_levels))


def restore(values):
    _levels.clear()
    for x, y, strength in values:
        pos = (x, y)
        _levels[pos] = strength
        chunk = world._chunks.get(x // world.CH)
        if chunk is not None and chunk[x % world.CH][y] in (WATER, LAVA):
            _active.add(pos)


def level(x, y):
    return _levels.get((x, y))


def is_source(x, y):
    return (world.block_at(x, y) in (WATER, LAVA)
            and (x, y) not in _levels)


def _flow_to(target, block, strength, flows, reactions):
    x, y = target
    other = world.block_at(x, y)
    if block == WATER and other == LAVA:
        reactions[target] = (OBSIDIAN if level(x, y) is None
                             else COBBLESTONE)
    elif other == AIR:
        old = flows.get(target)
        if old is None or old[0] == block and strength < old[1]:
            flows[target] = (block, strength)
        elif old[0] != block:
            reactions[target] = OBSIDIAN
    elif other == block:
        old_strength = _levels.get(target, 0)
        if strength < old_strength:
            flows[target] = (block, strength)


def tick(player_x, player_y, radius=24):
    global _clock
    _clock += 1
    if _clock % 4:
        return ()
    positions = [pos for pos in _active
                 if abs(pos[0] - player_x) <= radius
                 and abs(pos[1] - player_y) <= radius]
    positions.sort()
    flows = {}
    reactions = {}
    for x, y in positions:
        block = world.block_at(x, y)
        if block not in (WATER, LAVA):
            _active.discard((x, y))
            continue
        strength = _levels.get((x, y), 0)
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            nx, ny = x + dx, y + dy
            other = world.block_at(nx, ny)
            if block == WATER and other == LAVA:
                reactions[(nx, ny)] = (
                    OBSIDIAN if _levels.get((nx, ny)) is None
                    else COBBLESTONE)
        if block == LAVA and _clock % 16:
            continue
        below = (x, y - 1)
        if world.block_at(*below) == AIR:
            _flow_to(below, block, strength, flows, reactions)
            continue
        if strength >= 7:
            continue
        next_strength = strength + 1
        _flow_to((x - 1, y), block, next_strength, flows, reactions)
        _flow_to((x + 1, y), block, next_strength, flows, reactions)

    changed = []
    for pos, result in reactions.items():
        if world.block_at(*pos) in (WATER, LAVA):
            world.set_block(pos[0], pos[1], result)
            changed.append(pos)
    for pos, (block, strength) in flows.items():
        if pos in reactions:
            continue
        old = world.block_at(*pos)
        if old == AIR:
            world.set_block(pos[0], pos[1], block)
            _levels[pos] = strength
            _active.add(pos)
            changed.append(pos)
        elif old == block and strength < _levels.get(pos, 0):
            _levels[pos] = strength
    return tuple(changed)
