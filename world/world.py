import world.terrain as terrain
from world.terrain import WORLD_H, CH
from core.blocks import AIR, BEDROCK, FURNACE, CHEST, FARMLAND
from core.blocks import WHEAT_BLOCKS, CARROT_BLOCKS, POTATO_BLOCKS
from core.blocks import is_crop
from core.world_options import WORLD_DEFAULT

# One block = 8x8 pixels: 48 columns by 24 visible rows on the 384x192 display.
TILE_SIZE = 8
SECTION_WIDTH = 384
SECTION_HEIGHT = 192
SECTION_COLUMNS = SECTION_WIDTH // TILE_SIZE     # 48
VIEW_ROWS = SECTION_HEIGHT // TILE_SIZE          # 24
SECTION_ROWS = VIEW_ROWS
SECTION_OVERLAP = 2
SECTION_STEP = SECTION_COLUMNS - SECTION_OVERLAP
SECTION_STEP_PIXELS = SECTION_STEP * TILE_SIZE
HUD_HEIGHT = 24
HUD_ROWS = (HUD_HEIGHT + TILE_SIZE - 1) // TILE_SIZE
HUD_BOTTOM_ROWS = 4          # keep the 32px hotbar area out of block targeting
COL_OFFSET = SECTION_COLUMNS // 2    # screen column 24 of section 0 is X = 0
SPAWN_Y = terrain.SPAWN_Y

MAX_CHUNKS = 6         # generated chunks kept in memory
_chunks = {}           # chunk index -> list of CH mutable columns
_edits = {}            # player changes: world_x -> {block_y: block_id}
_furnaces = {}         # (world_x, y) -> mutable furnace state
_chests = {}           # (world_x, y) -> nine (item, count) pairs
_crop_progress = {}    # (world_x, y) -> bounded growth counter
_crop_clock = 0
_dimension = 0
_dimension_states = {}
MAX_CROPS = 400
CROP_GROW_TICKS = 4800
_generation_seed = None
EMPTY_FURNACE = [None, 0, None, 0, None, 0, 0, 0, 0]
EMPTY_CHEST = [None, 0, 0] * 9
_chunk_manager = None
_active_world_name = None
_last_world_error = ""


def create_world(name=None, spawn_x=None, spawn_y=None, spawn_z=0):
    global _chunk_manager, _active_world_name, _last_world_error
    global _generation_seed
    _chunk_manager = None
    _active_world_name = None
    _last_world_error = ""
    if name is None:
        name = "world1"
    if (not name or "/" in name or "\\" in name
            or "\n" in name or "\r" in name):
        _last_world_error = "invalid world name"
        return None
    import core.noise as noise
    _active_world_name = name
    _generation_seed = noise.SEED
    return name


def open_world(name):
    global _chunk_manager, _active_world_name, _last_world_error
    global _generation_seed
    import world.world_persistence as world_persistence
    _chunk_manager = None
    _active_world_name = None
    _last_world_error = ""
    manager = world_persistence.ChunkManager()
    info = manager.open(name)
    if info is None:
        _last_world_error = manager.error
        return None
    _chunk_manager = manager
    _active_world_name = name
    metadata_seed = info.get("generation_seed")
    if metadata_seed is not None:
        import core.noise as noise
        noise.set_seed(metadata_seed)
        terrain.reset_cache()
        _generation_seed = metadata_seed
    else:
        import core.noise as noise
        import persistence.save_data as save_data
        saved_state = save_data.load()
        fallback_seed = save_data.DEFAULT_SEED
        if saved_state is not None:
            candidate = saved_state[1]
            if (isinstance(candidate, int) and not isinstance(candidate, bool)
                    and 0 <= candidate <= 65535):
                fallback_seed = candidate
        noise.set_seed(fallback_seed)
        terrain.reset_cache()
        _generation_seed = fallback_seed
    return info


def active_world_name():
    return _active_world_name


def last_world_error():
    return _last_world_error


def active_world_dir():
    if _chunk_manager is None:
        return None
    return _chunk_manager.world_dir


def world_names():
    import world.world_persistence as world_persistence
    return world_persistence.ChunkManager().world_names()


def save_world_metadata(player_x, player_y, player_z,
                        chunk_x, chunk_z):
    if _chunk_manager is None:
        return False
    info = _chunk_manager.load_info()
    if info is None:
        spawn_x = player_x
        spawn_y = player_y
        spawn_z = player_z
    else:
        spawn_x = info.get("spawn_x", player_x)
        spawn_y = info.get("spawn_y", player_y)
        spawn_z = info.get("spawn_z", player_z)
    return _chunk_manager.save_info(
        _active_world_name, player_x, player_y, player_z,
        chunk_x, chunk_z, spawn_x, spawn_y, spawn_z,
        generation_seed=_generation_seed)


def save_world():
    if _chunk_manager is None:
        return False
    return _chunk_manager.save_all()


def unload_world():
    if _chunk_manager is None:
        return True
    result = _chunk_manager.save_all()
    _chunk_manager.loaded.clear()
    _chunk_manager.modified.clear()
    return result


def generation_seed():
    return _generation_seed


def reset(seed=None, world_type=WORLD_DEFAULT):
    global _crop_clock, _dimension, _chunk_manager, _active_world_name
    global _last_world_error, _generation_seed
    _chunk_manager = None
    _active_world_name = None
    _last_world_error = ""
    if seed is not None:
        import core.noise as noise
        noise.set_seed(seed)
        _generation_seed = noise.SEED
    else:
        import core.noise as noise
        noise.reset_cache()
        _generation_seed = noise.SEED
    terrain.set_world_type(world_type)
    terrain.reset_cache()
    _chunks.clear()
    _edits.clear()
    _furnaces.clear()
    _chests.clear()
    _crop_progress.clear()
    _crop_clock = 0
    _dimension = 0
    _dimension_states.clear()
    import world.fluid_simulation as fluid_simulation
    fluid_simulation.reset()


def base(section_x):
    # Adjacent views advance by 46 columns, sharing the previous view's last 2.
    return section_x * SECTION_STEP - COL_OFFSET


def surface_at(world_x):
    return info(world_x)[0]


def info(world_x):
    import world.dimension_terrain as dimension_terrain
    return dimension_terrain.info(_dimension, world_x)


def _chunk(cx):
    ch = _chunks.get(cx)
    if ch is None:
        if len(_chunks) >= MAX_CHUNKS:
            far = None
            far_d = -1
            for k in _chunks:
                d = k - cx
                if d < 0:
                    d = -d
                if d > far_d:
                    far_d = d
                    far = k
            del _chunks[far]
            import world.fluid_simulation as fluid_simulation
            fluid_simulation.forget_chunk(far)
        import world.dimension_terrain as dimension_terrain
        ch = dimension_terrain.chunk(_dimension, cx)
        x0 = cx * CH
        structure_chests = ()
        if (_dimension == 0
                and terrain.world_type() == WORLD_DEFAULT):
            import world.structures as structures
            structure_chests = structures.decorate_chunk(cx, ch)
        for i in range(CH):
            e = _edits.get(x0 + i)
            if e:
                for y in e:
                    ch[i][y] = e[y]
        for x, y, loot in structure_chests:
            if ch[x - x0][y] == CHEST and (x, y) not in _chests:
                _chests[(x, y)] = list(loot)
        _chunks[cx] = ch
        import world.fluid_simulation as fluid_simulation
        fluid_simulation.remember_chunk(cx, ch)
    return ch


def restore(edits, furnaces=(), crops=(), crop_clock=0, chests=(), fluids=()):
    global _crop_clock
    import world.fluid_simulation as fluid_simulation
    fluid_simulation.reset()
    _edits.clear()
    for world_x, changes in edits:
        _edits[world_x] = dict(changes)
    _furnaces.clear()
    for x, y, state in furnaces:
        _furnaces[(x, y)] = list(state)
    _chests.clear()
    for x, y, state in chests:
        if len(state) == 18:
            upgraded = []
            for index in range(0, 18, 2):
                upgraded.extend((state[index], state[index + 1], 0))
            state = upgraded
        _chests[(x, y)] = list(state)
    _crop_progress.clear()
    for x, y, progress in crops:
        if len(_crop_progress) >= MAX_CROPS:
            break
        if is_crop(block_at(x, y)):
            _crop_progress[(x, y)] = max(0, min(CROP_GROW_TICKS, progress))
    _crop_clock = crop_clock % 20
    fluid_simulation.restore(fluids)


def saved_furnaces():
    return tuple((pos[0], pos[1], tuple(state))
                 for pos, state in sorted(_furnaces.items()))


def saved_chests():
    return tuple((pos[0], pos[1], tuple(state))
                 for pos, state in sorted(_chests.items()))


def saved_crops():
    return tuple((pos[0], pos[1], progress)
                 for pos, progress in sorted(_crop_progress.items()))


def tick_crops():
    import world.farming as farming
    changed = []
    stale = []
    for pos in _crop_progress:
        x, y = pos
        previous = _crop_progress[pos]
        if previous >= CROP_GROW_TICKS:
            continue
        progress = previous + 1
        previous_target = (previous * (len(WHEAT_BLOCKS) - 1)
                           // CROP_GROW_TICKS)
        target_stage = (progress * (len(WHEAT_BLOCKS) - 1)
                        // CROP_GROW_TICKS)
        if target_stage <= previous_target:
            _crop_progress[pos] = progress
            continue
        block = block_at(x, y)
        stages = None
        for crop_stages in (WHEAT_BLOCKS, CARROT_BLOCKS, POTATO_BLOCKS):
            if block in crop_stages:
                stages = crop_stages
                break
        if stages is None:
            stale.append(pos)
            continue
        stage = stages.index(block)
        if stage == len(stages) - 1:
            _crop_progress[pos] = CROP_GROW_TICKS
            continue
        if target_stage > stage:
            if farming.can_grow(x, y):
                set_block(x, y, stages[target_stage])
                changed.append(pos)
            else:
                progress = (((stage + 1) * CROP_GROW_TICKS
                             + len(stages) - 2)
                            // (len(stages) - 1)) - 1
        _crop_progress[pos] = progress
    for pos in stale:
        _crop_progress.pop(pos, None)
    return tuple(changed)


def furnace_at(world_x, y):
    if block_at(world_x, y) != FURNACE:
        return None
    state = _furnaces.get((world_x, y))
    if state is None:
        state = list(EMPTY_FURNACE)
        _furnaces[(world_x, y)] = state
    return state


def chest_at(world_x, y):
    if block_at(world_x, y) != CHEST:
        return None
    state = _chests.get((world_x, y))
    if state is None:
        state = list(EMPTY_CHEST)
        _chests[(world_x, y)] = state
    return state


def furnaces_near(world_x, radius):
    result = []
    for pos in _furnaces:
        if abs(pos[0] - world_x) <= radius:
            result.append((pos[0], pos[1], _furnaces[pos]))
    return result


def column(world_x):
    return _chunk(world_x // CH)[world_x % CH]


def block_at(world_x, y):
    if y < 0:
        return BEDROCK
    if y >= WORLD_H:
        return AIR
    return column(world_x)[y]


def set_block(world_x, y, block_id):
    if y < 0 or y >= WORLD_H:
        return ()
    old = block_at(world_x, y)
    pos = (world_x, y)
    contents = []
    if old == FURNACE and block_id != FURNACE:
        state = _furnaces.get(pos)
        if state is not None:
            for offset in (0, 2, 4):
                if state[offset] is not None and state[offset + 1] > 0:
                    contents.append((state[offset], state[offset + 1], 0))
    elif old == CHEST and block_id != CHEST:
        state = _chests.get(pos)
        if state is not None:
            for offset in range(0, len(state), 3):
                if state[offset] is not None and state[offset + 1] > 0:
                    contents.append((state[offset], state[offset + 1],
                                     state[offset + 2]))
    if old == FARMLAND and block_id != FARMLAND:
        above = block_at(world_x, y + 1)
        if is_crop(above):
            set_block(world_x, y + 1, AIR)
    column(world_x)[y] = block_id
    if old == FURNACE and block_id != FURNACE:
        _furnaces.pop(pos, None)
    elif block_id == FURNACE and old != FURNACE:
        _furnaces[pos] = list(EMPTY_FURNACE)
    if old == CHEST and block_id != CHEST:
        _chests.pop(pos, None)
    elif block_id == CHEST and old != CHEST:
        _chests[pos] = list(EMPTY_CHEST)
    if is_crop(old) and not is_crop(block_id):
        _crop_progress.pop(pos, None)
    elif is_crop(block_id) and not is_crop(old):
        if len(_crop_progress) < MAX_CROPS:
            _crop_progress[pos] = 0
    if old != block_id:
        import world.fluid_simulation as fluid_simulation
        fluid_simulation.block_changed(world_x, y, block_id)
    edits = _edits.get(world_x)
    if edits is None:
        edits = {}
        _edits[world_x] = edits
    edits[y] = block_id
    return tuple(contents)


def dimension():
    return _dimension


def switch_dimension(target):
    import world.world_dimensions as world_dimensions
    return world_dimensions.switch(target)


def saved_dimensions():
    import world.world_dimensions as world_dimensions
    return world_dimensions.saved()


def restore_dimensions(states, current=0):
    import world.world_dimensions as world_dimensions
    world_dimensions.restore(states, current)
