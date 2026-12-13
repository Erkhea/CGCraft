import world.world as world
from core.blocks import AIR, GRASS, is_crop, drops_for
import world.farming as farming

TILE = world.TILE_SIZE


def break_block(survival, block, world_x, wy, player, section_x):
    if is_crop(block):
        if survival.creative:
            world.set_block(world_x, wy, AIR)
            survival.changed = (world_x, wy)
            survival.hud_dirty = True
        elif farming.harvest(world_x, wy, survival.inventory):
            survival.changed = (world_x, wy)
            survival.hud_dirty = True
        return
    if not survival.creative:
        drop = drops_for(block, survival.items[survival.selected],
                         world_x, wy)
        drops = []
        if drop != AIR:
            drops.append((drop, 1))
        if block == GRASS:
            drops.extend(farming.grass_drops(world_x, wy))
        if not survival.inventory.give_many(drops):
            return
        if drops:
            survival.hud_dirty = True
        survival.damage_tool(survival.selected)
    contents = world.set_block(world_x, wy, AIR)
    if not survival.creative:
        for item, count, damage in contents:
            if survival.drop_item is not None:
                survival.drop_item(item, count,
                                   world_x * TILE + TILE // 2,
                                   wy * TILE + TILE // 2, damage)
            elif not survival.inventory.give(item, count):
                return
    survival._settle(world_x, wy + 1, player, section_x)
    survival.changed = (world_x, wy)
    survival.hud_dirty = True
