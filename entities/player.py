from core.controls import KEY_JUMP, KEY_MOVE_LEFT, KEY_MOVE_RIGHT
from core.controls import KEY_SPRINT, KEY_SNEAK
from core.blocks import BLOCK_SOLID, is_fluid
from world.terrain import WORLD_H
import world.world as world

PLAYER_WIDTH = 8
PLAYER_HEIGHT = 16
HIT_LEFT = 1
HIT_WIDTH = 6
GRAVITY = 1
MAX_FALL_SPEED = 4
JUMP_SPEED = 6          # rises far enough to clear an 8px block
SWIM_UP = 3
SWIM_SINK = 1
TILE = world.TILE_SIZE
# The keypad only reports one key at a time, so you can't hold "move" while
# pressing "jump". With this on, walking into a 1-block step climbs it.
AUTO_STEP = True
# x is a pixel position inside the current section (0..383).
# y is the height of the player's FEET in pixels above the bottom of the
# world (y // TILE_SIZE is the Minecraft-style Y coordinate). It grows up.


class Player:
    def __init__(self, x, y, creative=False):
        self.x = x
        self.y = y
        self.fall_speed = 0     # positive = falling
        self.fall_dist = 0      # pixels fallen since the last upward move
        self.landed = 0         # set on landing; the vitals code reads it
        self.sprinting = False
        self.sneaking = False
        self.creative = creative
        self.flying = False
        self.swim = False
        self.last_key = None
        self.facing = 1
        self.walk = 0
        self.frame = 0          # 0 = standing legs, 1 = striding legs

    def block_x(self, section_x):
        # World X coordinate (block column) of the middle of the player.
        return world.base(section_x) + (self.x + PLAYER_WIDTH // 2) // TILE

    def block_y(self):
        # World Y coordinate of the player's feet.
        return self.y // TILE

    def drop_to_ground(self, section_x):
        flying = self.flying
        self.flying = False
        try:
            while (self.y > 0
                   and not self.collides(self.x, self.y - 1, section_x)):
                self.y -= 1
        finally:
            self.flying = flying

    def in_water(self, section_x):
        # True in water or lava (both slow you down and let you swim).
        col = self.block_x(section_x)
        return (is_fluid(world.block_at(col, (self.y + 2) // TILE))
                or is_fluid(world.block_at(
                    col, (self.y + PLAYER_HEIGHT - 2) // TILE)))

    def update(self, key_code, section_x):
        if key_code != self.last_key:       # toggles only on a fresh press
            if key_code == KEY_SPRINT:
                if self.creative:
                    self.flying = not self.flying
                    self.fall_speed = 0
                    if self.flying:
                        self.sprinting = False
                        self.sneaking = False
                else:
                    self.sprinting = not self.sprinting
                    if self.sprinting:
                        self.sneaking = False
            elif (key_code == KEY_SNEAK
                  and not (self.creative and self.flying)):
                self.sneaking = not self.sneaking
                if self.sneaking:
                    self.sprinting = False
        self.last_key = key_code
        self.swim = self.in_water(section_x)
        if self.swim:
            self.fall_dist = 0

        moving = False
        if key_code == KEY_MOVE_LEFT:
            self.facing = -1
            moving = True
            self._move_horizontal(-1, section_x)
        elif key_code == KEY_MOVE_RIGHT:
            self.facing = 1
            moving = True
            self._move_horizontal(1, section_x)
        elif key_code == KEY_JUMP and not self.flying:
            if self.swim:
                self.fall_speed = -SWIM_UP
            elif self.collides(self.x, self.y - 1, section_x):
                self.fall_speed = -JUMP_SPEED
        if moving:
            self.walk += 1
            self.frame = (self.walk // 3) & 1
        else:
            self.frame = 0

        if self.flying:
            max_y = WORLD_H * TILE - PLAYER_HEIGHT
            if key_code == KEY_JUMP:
                self.y = min(max_y, self.y + 2)
            elif key_code == KEY_SNEAK:
                self.y = max(0, self.y - 2)
            self.fall_speed = 0
            self.fall_dist = 0
        else:
            cap = MAX_FALL_SPEED
            if self.swim:
                cap = SWIM_SINK
            self.fall_speed = min(self.fall_speed + GRAVITY, cap)
            self._move_vertical(section_x)
        if self.y < 0:                      # the world floor is Y = 0
            self.y = 0
            self.fall_speed = 0

        if self.x < 0:
            section_x -= 1
            self.x += world.SECTION_STEP_PIXELS
        elif self.x + PLAYER_WIDTH > world.SECTION_WIDTH:
            section_x += 1
            self.x -= world.SECTION_STEP_PIXELS
        return section_x

    def _move_horizontal(self, direction, section_x):
        if self.sprinting:
            distance = 4
        elif self.sneaking:
            distance = 1
        else:
            distance = 2
        if self.swim:
            distance = max(1, distance // 2)

        for step in range(distance):
            next_x = self.x + direction
            # The block columns under the hitbox only change when an edge
            # crosses a tile border, so skip the collision test otherwise.
            if direction > 0:
                edge = (self.x + HIT_LEFT + HIT_WIDTH) % TILE == 0
            else:
                edge = (self.x + HIT_LEFT) % TILE == 0
            if not edge or not self.collides(next_x, self.y, section_x):
                if (edge and self.sneaking and not self.swim
                        and self.collides(self.x, self.y - 1, section_x)
                        and not self.collides(next_x, self.y - 1, section_x)):
                    break                   # sneaking: never walk off a ledge
                self.x = next_x
            elif (AUTO_STEP and not self.sneaking
                  and (self.swim or self.collides(self.x, self.y - 1, section_x))
                  and not self.collides(self.x, self.y + TILE, section_x)
                  and not self.collides(next_x, self.y + TILE, section_x)):
                self.y += TILE
                self.x = next_x
            else:
                break

    def _move_vertical(self, section_x):
        # The rows the hitbox touches only change when y is a multiple of
        # TILE, so the (slow) collision test only runs on those pixels.
        if self.fall_speed > 0:             # falling: y decreases
            for step in range(self.fall_speed):
                if self.y <= 0 or (self.y % TILE == 0
                                   and self.collides(self.x, self.y - 1,
                                                     section_x)):
                    self.fall_speed = 0
                    if self.fall_dist > 0 and not self.swim:
                        self.landed = self.fall_dist
                    self.fall_dist = 0
                    return
                self.y -= 1
                self.fall_dist += 1
        elif self.fall_speed < 0:           # rising: y increases
            self.fall_dist = 0
            for step in range(-self.fall_speed):
                if self.y % TILE == 0 and self.collides(self.x, self.y + 1,
                                                        section_x):
                    self.fall_speed = 0
                    return
                self.y += 1

    def collides(self, x, y, section_x):
        if self.flying:
            return False
        left = (x + HIT_LEFT) // TILE
        right = (x + HIT_LEFT + HIT_WIDTH - 1) // TILE
        bottom = y // TILE
        top = (y + PLAYER_HEIGHT - 1) // TILE
        if bottom < 0:
            return True                     # below the world is bedrock
        if top >= WORLD_H:
            top = WORLD_H - 1
        base = world.base(section_x)
        for tx in range(left, right + 1):
            col = world.column(base + tx)   # one column lookup per tile x
            for ty in range(bottom, top + 1):
                if BLOCK_SOLID[col[ty]]:
                    return True
        return False
