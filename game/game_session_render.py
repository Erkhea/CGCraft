import world.world as world
import rendering.renderer as renderer
import rendering.hud as hud
import inventory.inventory_ui as inventory_ui
import entities.dropped_item_renderer as dropped_item_renderer


def draw_all(game):
    game.sky_night = game.is_night()
    renderer.set_night(game.sky_night)
    renderer.draw_section(game.section_x, game.camera.row)
    cursor = game.survival.cursor(game.player, game.section_x,
                                  game.camera.row)
    if cursor:
        renderer.draw_cursor(cursor[0], cursor[1], cursor[2])
    for drop in game.drops.drops:
        dropped_item_renderer.draw(drop[0], drop[3], drop[4],
                                   game.section_x, game.camera.row)
    renderer.draw_player(game.player)
    hud.draw_hud(game.survival.items, game.survival.counts,
                 game.survival.selected,
                 game.player.block_x(game.section_x),
                 game.player.block_y(), game.survival.get_health(),
                 game.survival.get_hunger(), game.survival.air,
                 game.survival.inventory.damages,
                 game.show_coordinates)
    renderer.show()
    game.survival.hud_dirty = False
    game.survival.status_dirty = False
    return cursor


def render_current(game):
    if game.survival.dead:
        game.cursor = draw_all(game)
        hud.draw_death()
        renderer.show()
    elif game.survival.inventory.is_open:
        inventory_ui.draw_inventory(
            game.survival.inventory, game.skin_index)
        renderer.show()
    else:
        game.cursor = draw_all(game)
    game.coords = (game.player.block_x(game.section_x),
                   game.player.block_y())


def render_frame(game, old_x, old_y, old_frame, old_section_x,
                 crop_events, drop_events, fluid_events):
    player = game.player
    survival = game.survival
    target_y = game.survival.target(player, game.section_x)[1]
    camera_moved = game.camera.update(player, target_y)
    if game.is_night() != game.sky_night:
        game.cursor = draw_all(game)
        game.coords = (player.block_x(game.section_x), player.block_y())
        if survival.dead:
            hud.draw_death()
            renderer.show()
        return
    if (game.section_x != old_section_x or camera_moved
            or survival.redraw or survival.dead):
        game.cursor = draw_all(game)
        game.coords = (player.block_x(game.section_x), player.block_y())
        if survival.dead:
            hud.draw_death()
            renderer.show()
        return
    new_cursor = survival.cursor(player, game.section_x, game.camera.row)
    new_coords = (player.block_x(game.section_x), player.block_y())
    moved = (player.x != old_x or player.y != old_y
             or player.frame != old_frame)
    changed = survival.changed
    if not (moved or changed or crop_events or drop_events or fluid_events
            or new_cursor != game.cursor
            or survival.hud_dirty or survival.status_dirty):
        return
    base = world.base(game.section_x)
    if moved:
        renderer.erase_player(old_x, old_y)
    for event in drop_events:
        if event[0] is not None:
            dropped_item_renderer.erase(event[0], event[1], game.section_x,
                                        game.camera.row)
    changed_row = -1
    if changed:
        col = changed[0] - base
        changed_row = game.camera.row - changed[1]
        if (0 <= col < world.SECTION_COLUMNS
                and 0 <= changed_row < world.VIEW_ROWS):
            renderer.draw_tile(col, changed_row,
                               world.block_at(changed[0], changed[1]))
    for crop_x, crop_y in crop_events:
        col = crop_x - base
        row = game.camera.row - crop_y
        if 0 <= col < world.SECTION_COLUMNS and 0 <= row < world.VIEW_ROWS:
            renderer.draw_tile(col, row, world.block_at(crop_x, crop_y))
    for fluid_x, fluid_y in fluid_events:
        col = fluid_x - base
        row = game.camera.row - fluid_y
        if 0 <= col < world.SECTION_COLUMNS and 0 <= row < world.VIEW_ROWS:
            renderer.draw_tile(col, row, world.block_at(fluid_x, fluid_y))
    if game.cursor and game.cursor != new_cursor:
        renderer.draw_tile(game.cursor[0], game.cursor[1],
                           world.block_at(base + game.cursor[0],
                                          game.camera.row - game.cursor[1]))
    if new_cursor and (moved or changed or fluid_events
                       or new_cursor != game.cursor):
        renderer.draw_cursor(new_cursor[0], new_cursor[1], new_cursor[2])
    for event in drop_events:
        if event[2] is not None:
            drop = event[2]
            dropped_item_renderer.draw(drop[0], drop[3], drop[4],
                                       game.section_x, game.camera.row)
    top_now = renderer.player_top(player.y)
    top_old = renderer.player_top(old_y)
    top_band = (top_now < renderer.HUD_HEIGHT
                or top_old < renderer.HUD_HEIGHT)
    bottom_band = (top_now + game.player_height > hud.HOTBAR_Y
                   or top_old + game.player_height > hud.HOTBAR_Y)
    if changed_row >= 0 and changed_row < world.HUD_ROWS:
        top_band = True
    if changed_row >= world.VIEW_ROWS - world.HUD_BOTTOM_ROWS:
        bottom_band = True
    for _, fluid_y in fluid_events:
        row = game.camera.row - fluid_y
        if 0 <= row < world.HUD_ROWS:
            top_band = True
        if row >= world.VIEW_ROWS - world.HUD_BOTTOM_ROWS:
            bottom_band = True
    renderer.draw_player(player)
    dynamic_events = bool(drop_events)
    if survival.status_dirty or top_band or dynamic_events:
        hud.draw_status(survival.get_health(), survival.get_hunger(),
                        survival.air)
    if survival.hud_dirty or bottom_band or dynamic_events:
        hud.draw_hotbar(survival.items, survival.counts, survival.selected,
                        game.survival.inventory.damages)
    if game.show_coordinates:
        if top_band or dynamic_events:
            hud.draw_top_hud(new_coords[0], new_coords[1])
        elif new_coords != game.coords:
            hud.draw_coords(new_coords[0], new_coords[1])
    renderer.show()
    game.cursor = new_cursor
    game.coords = new_coords
    survival.hud_dirty = False
    survival.status_dirty = False
