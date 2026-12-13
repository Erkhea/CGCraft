import world.world as world
from core.blocks import is_solid
from inventory.items import stack_limit


class DroppedItemSystem:
    def __init__(self):
        self.drops = []
        self.drop_events = []

    def drop_item(self, item, count, x, y, damage=0):
        if item is None or count <= 0:
            return False
        limit = stack_limit(item)
        while count > 0:
            amount = min(count, limit)
            entity = [item, amount, damage, x, y, 0]
            self.drops.append(entity)
            self.drop_events.append((None, None, entity))
            count -= amount
        return True

    def update(self, player, section_x, survival):
        self.drop_events = []
        kept = []
        player_x = (section_x * world.SECTION_STEP_PIXELS + player.x
                    - world.COL_OFFSET * world.TILE_SIZE)
        player_y = player.y
        for entity in self.drops:
            item, count, damage, x, y, age = entity
            old_x, old_y = x, y
            age += 1
            if y > 0 and not is_solid(world.block_at(
                    x // world.TILE_SIZE,
                    (y - 1) // world.TILE_SIZE)):
                y -= 1
            picked_up = False
            if (not survival.inventory.is_open
                    and abs(x - player_x - 4) <= 12
                    and abs(y - player_y - 8) <= 14
                    and survival.inventory.give(item, count)):
                if damage:
                    changed = survival.inventory.last_changed
                    if changed:
                        survival.inventory.damages[changed[0]] = damage
                survival.hud_dirty = True
                picked_up = True
            if picked_up or age >= 6000:
                self.drop_events.append((old_x, old_y, None))
                continue
            entity[:] = [item, count, damage, x, y, age]
            kept.append(entity)
            if (old_x, old_y) != (x, y):
                self.drop_events.append((old_x, old_y, entity))
        self.drops = kept
        return self.drop_events

    def save_state(self):
        return tuple(tuple(entity) for entity in self.drops)

    def load_state(self, states):
        self.drops = [list(state) for state in states]
        self.drop_events = []
