def drop_inventory(game):
    import world.world as world
    from entities.player import PLAYER_HEIGHT, PLAYER_WIDTH
    inventory = game.survival.inventory
    x = (game.section_x * world.SECTION_STEP_PIXELS
         + game.player.x - world.COL_OFFSET * world.TILE_SIZE
         + PLAYER_WIDTH // 2)
    y = game.player.y + PLAYER_HEIGHT // 2
    for index in range(len(inventory.items)):
        item = inventory.items[index]
        count = inventory.counts[index]
        if item is not None and count > 0:
            game.drops.drop_item(item, count, x, y,
                                 inventory.damages[index])
    for item in inventory.equipment:
        if item is not None:
            game.drops.drop_item(item, 1, x, y)
    if inventory.held_item is not None and inventory.held_count > 0:
        game.drops.drop_item(inventory.held_item, inventory.held_count,
                             x, y, inventory.held_damage)
    for grid in (inventory.crafting_2x2, inventory.crafting_3x3):
        for index in range(len(grid.items)):
            item = grid.items[index]
            count = grid.counts[index]
            if item is not None and count > 0:
                game.drops.drop_item(item, count, x, y, grid.damages[index])
        grid.items[:] = [None] * len(grid.items)
        grid.counts[:] = [0] * len(grid.counts)
        grid.damages[:] = [0] * len(grid.damages)
        grid.invalidate()
    inventory.items[:] = [None] * len(inventory.items)
    inventory.counts[:] = [0] * len(inventory.counts)
    inventory.damages[:] = [0] * len(inventory.damages)
    inventory.equipment[:] = [None] * len(inventory.equipment)
    inventory.held_item = None
    inventory.held_count = 0
    inventory.held_damage = 0
    inventory.is_open = False
    game.survival.job = None
    game.survival.progress = 0
    game.survival.hud_dirty = True
