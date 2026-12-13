import world.world as world
import world.fluid_simulation as fluid_simulation
from core.dimensions import OVERWORLD, NETHER, END


def _snapshot():
    edits = tuple((x, tuple(sorted(changes.items())))
                  for x, changes in sorted(world._edits.items()))
    return ((), edits,
            world.saved_furnaces(), world.saved_crops(),
            world._crop_clock, world.saved_chests(),
            fluid_simulation.saved())


def switch(target):
    if target not in (OVERWORLD, NETHER, END):
        return False
    if target == world._dimension:
        return True
    world._dimension_states[world._dimension] = _snapshot()
    world._dimension = target
    world._chunks.clear()
    state = world._dimension_states.get(target)
    if state is None:
        world.restore((), (), (), 0, (), ())
    else:
        world.restore(state[1], state[2], state[3], state[4], state[5],
                      state[6])
    return True


def saved():
    states = dict(world._dimension_states)
    states[world._dimension] = _snapshot()
    result = []
    for dimension in sorted(states):
        state = states[dimension]
        result.append((dimension,) + state)
    return tuple(result)


def restore(values, current=OVERWORLD):
    world._dimension_states.clear()
    for entry in values:
        world._dimension_states[entry[0]] = entry[1:]
    world._dimension = current
    state = world._dimension_states.get(current)
    if state is None:
        world.restore((), (), (), 0, (), ())
    else:
        world.restore(state[1], state[2], state[3], state[4], state[5],
                      state[6])
