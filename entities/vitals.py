# Health, hunger, air, fall / lava / drowning damage and death.
import world.world as world
from core.blocks import WATER, LAVA, armor_points
from core.controls import KEY_JUMP, KEY_MOVE_LEFT, KEY_MOVE_RIGHT
from core.world_options import DIFFICULTY_NORMAL, DIFFICULTY_PEACEFUL

MAX_HEALTH = 20
MAX_HUNGER = 20
MAX_AIR = 20           # 20 units = 10 bubbles
EXHAUST_LIMIT = 300    # exhaustion points that cost one hunger point


def _clamp_points(value, maximum):
    if value < 0:
        return 0
    if value > maximum:
        return maximum
    return int(value)


class Vitals:
    def __init__(self, difficulty=DIFFICULTY_NORMAL, creative=False):
        self._health = MAX_HEALTH
        self._hunger = MAX_HUNGER
        self.air = MAX_AIR
        self.exhaust = 0
        self.timer = 0
        self.dead = False
        self.difficulty = difficulty
        self.creative = creative
        self.status_dirty = True

    def get_health(self):
        return self._health

    def set_health(self, value):
        value = _clamp_points(value, MAX_HEALTH)
        if value != self._health:
            self._health = value
            self.status_dirty = True

    def change_health(self, amount):
        self.set_health(self._health + amount)

    def get_hunger(self):
        return self._hunger

    def set_hunger(self, value):
        value = _clamp_points(value, MAX_HUNGER)
        if value != self._hunger:
            self._hunger = value
            self.status_dirty = True

    def change_hunger(self, amount):
        self.set_hunger(self._hunger + amount)

    def armor(self):
        points = 0
        inventory = getattr(self, "inventory", None)
        if inventory is None:
            return points
        eq = inventory.equipment
        for i in range(len(eq)):
            if eq[i] is not None:
                points += armor_points(eq[i])
        return points

    def hurt(self, amount):
        # Armour absorbs 4% per point (like 1.12); always at least 1.
        if self.creative or amount <= 0:
            return
        amount = (amount * (100 - self.armor() * 4) + 99) // 100
        if amount < 1:
            amount = 1
        self.change_health(-amount)
        if self._health <= 0:
            self.dead = True

    def revive(self):
        self.dead = False
        self.exhaust = 0
        self.air = MAX_AIR
        self.set_health(MAX_HEALTH)
        self.set_hunger(MAX_HUNGER)
        self.status_dirty = True

    def tick(self, key, player, section_x):
        self.timer += 1
        t = self.timer
        if self.creative:
            self.set_health(MAX_HEALTH)
            self.set_hunger(MAX_HUNGER)
            self.air = MAX_AIR
            self.exhaust = 0
            player.landed = 0
            return
        tile = world.TILE_SIZE
        col = player.block_x(section_x)
        feet = world.block_at(col, (player.y + 2) // tile)
        body = world.block_at(col, (player.y + 8) // tile)
        head = world.block_at(col, (player.y + 13) // tile)

        if player.landed:                       # fall damage: 1 per block
            self.hurt(player.landed // tile - 3)    # beyond the first 3
            player.landed = 0
        if feet == LAVA or body == LAVA:
            if t % 15 == 0:
                self.hurt(4)
        if head == WATER:                       # drowning
            if t % 10 == 0 and self.air > 0:
                self.air -= 1
                self.status_dirty = True
            if self.air == 0 and t % 20 == 0:
                self.hurt(2)
        elif self.air < MAX_AIR:
            self.air += 4
            if self.air > MAX_AIR:
                self.air = MAX_AIR
            self.status_dirty = True

        if self.difficulty == DIFFICULTY_PEACEFUL:
            self.set_hunger(MAX_HUNGER)
            if t % 10 == 0:
                self.change_health(1)
            return

        if key == KEY_MOVE_LEFT or key == KEY_MOVE_RIGHT:
            self.exhaust += 3 if player.sprinting else 1
        elif key == KEY_JUMP:
            self.exhaust += 3
        if self._hunger <= 6:
            player.sprinting = False            # too hungry to sprint
        if self._hunger >= 18 and self._health < MAX_HEALTH and t % 40 == 0:
            self.change_health(1)
            self.exhaust += 6
        if self._hunger == 0 and t % 60 == 0 and self._health > 1:
            self.change_health(-1)
        if self.exhaust >= EXHAUST_LIMIT:
            self.exhaust -= EXHAUST_LIMIT
            self.change_hunger(-1)
