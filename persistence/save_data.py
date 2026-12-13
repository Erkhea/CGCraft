import core.noise as noise
import world.terrain as terrain
import world.world as world
from core.blocks import INVENTORY_SLOTS
from persistence.literal_parser import literal_eval
from persistence.save_format import VERSION, checksum, valid_payload
from core.world_options import (DIFFICULTY_NORMAL, GAMEMODE_CREATIVE,
                           GAMEMODE_SURVIVAL, WORLD_DEFAULT)

SAVE_FILES = ("calccraft_a.sav", "calccraft_b.sav")
MAX_SAVE_CHARS = 4194304
MAGIC = "CALCCRAFT1"
DEFAULT_SEED = 37
_save_states = {}


def _active_save_files():
    directory = world.active_world_dir()
    if directory is None:
        return None
    if "/" in directory:
        return tuple(directory + "/" + name for name in SAVE_FILES)
    return tuple(directory + "_" + name for name in SAVE_FILES)


def _upgrade(data):
    if not isinstance(data, tuple):
        return None
    if len(data) == 38 and data[0] == VERSION:
        return data
    if len(data) == 37 and data[0] == 6:
        flags = data[25]
        if not isinstance(flags, tuple) or len(flags) != 7:
            return None
        return ((VERSION,) + data[1:25] + (flags + (False,),) + data[26:]
                + ((DIFFICULTY_NORMAL, GAMEMODE_SURVIVAL, WORLD_DEFAULT),))
    if len(data) == 37 and data[0] == 5:
        dimensions = data[36]
        if (not isinstance(dimensions, tuple) or len(dimensions) != 2
                or not isinstance(dimensions[1], tuple)):
            return None
        states = []
        for entry in dimensions[1]:
            if not isinstance(entry, tuple):
                return None
            if len(entry) == 7:
                entry += ((),)
            elif len(entry) != 8:
                return None
            states.append(entry)
        return _upgrade((6,) + data[1:36]
                        + ((dimensions[0], tuple(states)),))
    if len(data) == 35 and data[0] == 4:
        if (not isinstance(data[34], tuple) or len(data[34]) > 10000):
            return None
        chests = []
        for entry in data[34]:
            if (not isinstance(entry, tuple) or len(entry) != 3
                    or not isinstance(entry[2], tuple)):
                return None
            x, y, state = entry
            if len(state) == 18:
                expanded = []
                for index in range(0, 18, 2):
                    expanded.extend((state[index], state[index + 1], 0))
                state = tuple(expanded)
            chests.append((x, y, state))
        chests = tuple(chests)
        dimensions = ((0, data[3], data[4], data[30], data[32], data[33],
                       chests),)
        return _upgrade((5,) + data[1:34] + (chests, (), (0, dimensions)))
    if len(data) == 34 and data[0] == 3:
        return _upgrade((4,) + data[1:] + ((),))
    if len(data) == 32 and data[0] == 2:
        mobs = data[31]
        if isinstance(mobs, tuple) and len(mobs) == 3:
            states = mobs[2]
            if isinstance(states, tuple):
                states = tuple(state + (600,)
                               if isinstance(state, tuple)
                               and len(state) == 8 else state
                               for state in states)
                mobs = mobs[:2] + (states,)
                data = data[:31] + (mobs,)
        data = (3,) + data[1:] + ((), 0)
        return _upgrade(data)
    if len(data) == 27 and data[0] == 1:
        old_screen = data[26]
        if not isinstance(old_screen, tuple) or len(old_screen) != 5:
            return None
        screen = old_screen + (0, None)
        data = ((2,) + data[1:26] + (screen, (0,) * INVENTORY_SLOTS,
                                     (0,) * 4, (0,) * 9, (), (0, 0, ())))
        return _upgrade(data)
    return None


def _read_slot(index):
    files = _active_save_files()
    if files is None:
        return None
    handle = None
    text = ""
    read_ok = False
    try:
        handle = open(files[index], "r")
        if handle is not None:
            text = handle.read(MAX_SAVE_CHARS + 1)
            read_ok = True
    except OSError:
        read_ok = False
    finally:
        if handle is not None:
            try:
                handle.close()
            except OSError:
                read_ok = False
    if not read_ok:
        return None
    if len(text) > MAX_SAVE_CHARS:
        return None
    try:
        envelope = literal_eval(text)
    except (ValueError, SyntaxError):
        return None
    if not isinstance(envelope, tuple) or len(envelope) != 4:
        return None
    magic, sequence, saved_checksum, original = envelope
    if (magic != MAGIC or not isinstance(sequence, int)
            or isinstance(sequence, bool) or sequence < 1
            or not isinstance(saved_checksum, int)
            or isinstance(saved_checksum, bool)
            or saved_checksum < 0 or saved_checksum >= 65521
            or not isinstance(original, tuple)):
        return None
    if saved_checksum != checksum(repr(original)):
        return None
    data = _upgrade(original)
    if data is None or not valid_payload(data):
        return None
    return sequence, data, index


def _latest():
    world_name = world.active_world_name()
    if world_name is None:
        return None
    if world_name in _save_states:
        return _save_states[world_name]
    a = _read_slot(0)
    b = _read_slot(1)
    if a is None:
        latest = b
    elif b is None or a[0] >= b[0]:
        latest = a
    else:
        latest = b
    _save_states[world_name] = latest
    return latest


def load():
    latest = _latest()
    if latest is None:
        return None
    return latest[1]


def has_valid_save():
    return _latest() is not None


def new_seed():
    latest = _latest()
    if latest is None:
        return DEFAULT_SEED
    return (latest[1][1] + 1) % 65536


def capture(game):
    inventory = game.survival.inventory
    grid2 = inventory.crafting_2x2
    grid3 = inventory.crafting_3x3
    screen_pos = None
    if inventory.screen_mode == "furnace":
        screen_pos = inventory.furnace_pos
    elif inventory.screen_mode == "chest":
        screen_pos = inventory.chest_pos
    elif inventory.screen_mode == "trade":
        if inventory.trader is not None:
            screen_pos = (inventory.trader.x, inventory.trader.y)
        else:
            screen_pos = inventory.trader_pos
    generation_seed = world.generation_seed()
    if (generation_seed is None or not isinstance(generation_seed, int)
            or isinstance(generation_seed, bool)
            or generation_seed < 0 or generation_seed > 65535):
        generation_seed = noise.SEED
    return (
        VERSION, generation_seed,
        (terrain.WORLD_H, world.CH, world.TILE_SIZE, world.SECTION_STEP),
        (), (),
        game.section_x, game.player.x, game.player.y, game.skin_index,
        game.survival.get_health(), game.survival.get_hunger(),
        game.survival.air, game.survival.exhaust, game.survival.timer,
        game.survival.dead, tuple(inventory.items), tuple(inventory.counts),
        tuple(inventory.equipment), tuple(grid2.items), tuple(grid2.counts),
        tuple(grid3.items), tuple(grid3.counts), inventory.selected,
        game.survival.aim_x, game.survival.aim_y,
        (game.player.sprinting, game.player.sneaking, game.player.facing,
         game.player.walk, game.player.frame, game.player.fall_speed,
         game.player.fall_dist, game.player.flying),
        (inventory.is_open, inventory.screen_mode, inventory.cursor,
         inventory.held_item, inventory.held_count, inventory.held_damage,
         screen_pos), tuple(inventory.damages), tuple(grid2.damages),
        tuple(grid3.damages), world.saved_furnaces(),
        (game.day_ticks, 0, ()), world.saved_crops(),
        world._crop_clock, world.saved_chests(),
        game.drops.save_state(),
        (world.dimension(), world.saved_dimensions()),
        game.world_options)


def save(game):
    data = capture(game)
    if not valid_payload(data):
        return False
    files = _active_save_files()
    world_name = world.active_world_name()
    if files is None or world_name is None:
        return False
    latest = _latest()
    sequence = 1
    target = 0
    if latest is not None:
        sequence = latest[0] + 1
        target = 1 - latest[2]
    text = repr((MAGIC, sequence, checksum(repr(data)), data))
    handle = None
    write_ok = False
    try:
        handle = open(files[target], "w")
        if handle is not None:
            handle.write(text)
            handle.flush()
            write_ok = True
    except OSError:
        write_ok = False
    finally:
        if handle is not None:
            try:
                handle.close()
            except OSError:
                write_ok = False
    if not write_ok:
        return False
    written = _read_slot(target)
    if (written is not None and written[0] == sequence
            and written[1] == data):
        _save_states[world_name] = written
        return True
    return False


def restore(game, data):
    # World metadata is authoritative.  The player-state seed remains a
    # compatibility check and must not silently regenerate a world.
    game.difficulty, game.gamemode, game.world_type = data[37]
    game.world_options = data[37]
    terrain.set_world_type(game.world_type)
    game.survival.difficulty = game.difficulty
    game.survival.creative = (game.gamemode == GAMEMODE_CREATIVE)
    game.day_ticks = data[31][0]
    world.restore_dimensions(data[36][1], data[36][0])
    game.section_x = data[5]
    game.player.x = data[6]
    game.player.y = data[7]
    game.skin_index = data[8]
    game.renderer.set_skin(data[8])
    survival = game.survival
    survival.set_health(data[9])
    survival.set_hunger(data[10])
    survival.air, survival.exhaust, survival.timer = data[11:14]
    survival.dead = data[14]
    inventory = survival.inventory
    inventory.items[:] = data[15]
    inventory.counts[:] = data[16]
    inventory.equipment[:] = data[17]
    inventory.damages[:] = data[27]
    grid2, grid3 = inventory.crafting_2x2, inventory.crafting_3x3
    grid2.items[:], grid2.counts[:], grid2.damages[:] = data[18], data[19], data[28]
    grid3.items[:], grid3.counts[:], grid3.damages[:] = data[20], data[21], data[29]
    grid2.invalidate()
    grid3.invalidate()
    inventory.selected = data[22]
    survival.selected = data[22]
    survival.aim_x, survival.aim_y = data[23], data[24]
    player = game.player
    (player.sprinting, player.sneaking, player.facing, player.walk,
     player.frame, player.fall_speed, player.fall_dist,
     player.flying) = data[25]
    screen = data[26]
    inventory.is_open, inventory.screen_mode, inventory.cursor = screen[:3]
    inventory.held_item, inventory.held_count, inventory.held_damage = screen[3:6]
    inventory.furnace_pos = screen[6] if screen[6] is not None else (0, 0)
    inventory.chest_pos = screen[6] if screen[1] == "chest" else (0, 0)
    inventory.trader_pos = screen[6] if screen[1] == "trade" else None
    from core.controls import KEY_EXE
    inventory.last_screen_key = KEY_EXE
    if inventory.screen_mode == "trade":
        inventory.screen_mode = "inventory"
        inventory.trader_pos = None
    game.drops.load_state(data[35])
    survival.hud_dirty = True
    survival.status_dirty = True
