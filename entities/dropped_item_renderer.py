import rendering.renderer as renderer
import world.world as world
from rendering.icons import draw_item


def draw(item, x, y, section_x, cam_row):
    sx = x - world.base(section_x) * world.TILE_SIZE - 4
    sy = (cam_row + 1) * world.TILE_SIZE - y - 4
    draw_item(item, sx, sy)


def erase(x, y, section_x, cam_row):
    sx = x - world.base(section_x) * world.TILE_SIZE - 4
    sy = (cam_row + 1) * world.TILE_SIZE - y - 4
    col0 = max(0, sx // world.TILE_SIZE)
    col1 = min(world.SECTION_COLUMNS - 1,
               (sx + 7) // world.TILE_SIZE)
    row0 = max(0, sy // world.TILE_SIZE)
    row1 = min(world.VIEW_ROWS - 1,
               (sy + 7) // world.TILE_SIZE)
    for row in range(row0, row1 + 1):
        ay0 = max(0, sy - row * world.TILE_SIZE)
        ay1 = min(world.TILE_SIZE, sy + 8 - row * world.TILE_SIZE)
        for col in range(col0, col1 + 1):
            ax0 = max(0, sx - col * world.TILE_SIZE)
            ax1 = min(world.TILE_SIZE, sx + 8 - col * world.TILE_SIZE)
            renderer.draw_tile(col, row,
                               world.block_at(world.base(section_x) + col,
                                              cam_row - row),
                               ax0, ay0, ax1, ay1)
