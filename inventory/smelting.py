from core.blocks import IRON, GOLD, IRON_INGOT, GOLD_INGOT, COAL_ITEM
from core.blocks import RAW_BEEF, COOKED_BEEF, RAW_PORK, COOKED_PORK
from core.blocks import RAW_CHICKEN, COOKED_CHICKEN, RAW_MUTTON, COOKED_MUTTON
from core.blocks import EGG, COOKED_EGG
from core.blocks import LOG_VARIANTS, PLANK_VARIANTS, STICK
from inventory.items import stack_limit

SMELTING_RECIPES = {
    IRON: IRON_INGOT, GOLD: GOLD_INGOT,
    RAW_BEEF: COOKED_BEEF, RAW_PORK: COOKED_PORK,
    RAW_CHICKEN: COOKED_CHICKEN, RAW_MUTTON: COOKED_MUTTON
}
SMELTING_RECIPES[EGG] = COOKED_EGG
_FUEL = {COAL_ITEM: 320, STICK: 15}
for _item in LOG_VARIANTS:
    _FUEL[_item] = 60
for _item in PLANK_VARIANTS:
    _FUEL[_item] = 30
SMELT_TICKS = 40


def fuel_ticks(item):
    return _FUEL.get(item, 0)


def _can_output(state, output):
    return (state[4] is None
            or (state[4] == output
                and state[5] < stack_limit(output)))


def tick(state):
    old = tuple(state)
    ingredient = state[0]
    output = SMELTING_RECIPES.get(ingredient)
    ready = output is not None and state[1] > 0 and _can_output(state, output)
    if state[7] <= 0 and ready and state[3] > 0:
        duration = fuel_ticks(state[2])
        if duration:
            state[3] -= 1
            if state[3] == 0:
                state[2] = None
            state[7] = duration
            state[8] = duration
    if state[7] > 0:
        state[7] -= 1
        if ready:
            state[6] += 1
            if state[6] >= SMELT_TICKS:
                if state[4] is None:
                    state[4] = output
                    state[5] = 1
                else:
                    state[5] += 1
                state[1] -= 1
                if state[1] <= 0:
                    state[0] = None
                    state[1] = 0
                state[6] = 0
    return tuple(state) != old
