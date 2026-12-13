import world.world as world
from entities.player import PLAYER_HEIGHT

T = world.TILE_SIZE
ROWS = world.VIEW_ROWS
TOP_BOUNDARY = world.HUD_HEIGHT
BOTTOM_BOUNDARY = (ROWS - world.HUD_BOTTOM_ROWS) * T
MIN_ROW = BOTTOM_BOUNDARY // T - 1
CENTER = 120             # initial player centre, lower to show more world above


class Camera:
    # row = world Y of the block row drawn at the top of the screen.
    def __init__(self):
        self.row = MIN_ROW

    def screen_y(self, py):
        # Screen y of the top edge of something whose top is py pixels
        # above the bottom of the world.
        return (self.row + 1) * T - py

    def centre(self, player):
        return self.screen_y(player.y + PLAYER_HEIGHT // 2)

    def snap(self, player, lead=0):
        r = (CENTER + lead + player.y + PLAYER_HEIGHT // 2) // T - 1
        if r < MIN_ROW:
            r = MIN_ROW
        self.row = r

    def update(self, player, target_y=None):
        old = self.row
        screen_top = self.screen_y(player.y + PLAYER_HEIGHT)
        screen_bottom = self.screen_y(player.y)
        if screen_top < TOP_BOUNDARY:
            shift = (TOP_BOUNDARY - screen_top + T - 1) // T
            self.row += shift
        elif screen_bottom > BOTTOM_BOUNDARY:
            shift = (screen_bottom - BOTTOM_BOUNDARY + T - 1) // T
            self.row -= shift
            if self.row < MIN_ROW:
                self.row = MIN_ROW
        if target_y is not None:
            target_row = self.row - target_y
            top_row = world.HUD_ROWS
            bottom_row = ROWS - world.HUD_BOTTOM_ROWS - 1
            if target_row < top_row:
                self.row += top_row - target_row
            elif target_row > bottom_row:
                self.row -= target_row - bottom_row
            if self.row < MIN_ROW:
                self.row = MIN_ROW
        return self.row != old
