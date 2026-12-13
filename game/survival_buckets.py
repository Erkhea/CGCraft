import world.world as world
import world.fluid_simulation as fluid_simulation
from core.blocks import AIR, WATER, LAVA, BUCKET, WATER_BUCKET, LAVA_BUCKET


def action(survival, item, block, x, y, col, player):
    if item == BUCKET and block in (WATER, LAVA):
        if not fluid_simulation.is_source(x, y):
            return None
        result = WATER_BUCKET if block == WATER else LAVA_BUCKET
        kind, fluid = "collect", AIR
    elif (item == WATER_BUCKET or item == LAVA_BUCKET) and block == AIR:
        if (survival._hits_player(col, y, player)
                or survival.counts[survival.selected] > 1
                and not survival.inventory.can_give(BUCKET, 1)):
            return None
        result = BUCKET
        kind = "place"
        fluid = WATER if item == WATER_BUCKET else LAVA
    else:
        return None
    if (survival.counts[survival.selected] > 1
            and not survival.inventory.can_give(result, 1)):
        return None
    return kind, result, fluid


def use(survival, action_data, x, y):
    _, result, fluid = action_data
    world.set_block(x, y, fluid)
    if survival.counts[survival.selected] > 1:
        survival.counts[survival.selected] -= 1
        survival.inventory.give(result, 1)
    else:
        survival.items[survival.selected] = result
        survival.counts[survival.selected] = 1
        survival.inventory.damages[survival.selected] = 0
    survival.changed = (x, y)
    survival.hud_dirty = True
