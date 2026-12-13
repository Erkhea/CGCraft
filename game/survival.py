import world.world as world
from core.blocks import AIR, BEDROCK, BLOCK_IDS, SAND, FARMLAND, FOOD, is_crop
from core.blocks import is_block, is_solid, is_fluid, mine_frames
from core.blocks import tool_kind, tool_max_durability
from core.blocks import HOTBAR_SLOTS
from core.controls import KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT
from core.controls import KEY_BREAK, KEY_PLACE, KEY_PREV_ITEM, KEY_NEXT_ITEM
from entities.player import PLAYER_HEIGHT, PLAYER_WIDTH, HIT_LEFT, HIT_WIDTH
from world.terrain import WORLD_H
from inventory.inventory import Inventory
from entities.vitals import Vitals, MAX_HUNGER
from core.world_options import DIFFICULTY_NORMAL, GAMEMODE_CREATIVE
from core.world_options import GAMEMODE_SURVIVAL
import world.farming as farming
import game.survival_mining as survival_mining
import game.survival_buckets as survival_buckets

TILE = world.TILE_SIZE
COLS = world.SECTION_COLUMNS
ROWS = world.VIEW_ROWS
HUD_ROWS = world.HUD_ROWS
HUD_BOTTOM_ROWS = world.HUD_BOTTOM_ROWS

REACH_SQ = 20        # you can target blocks up to ~4.5 blocks away
PLACE_FRAMES = 6     # frames you hold PLACE to put a block down
EAT_FRAMES = 24      # frames you hold PLACE to eat food
GRACE = 3            # frames you may let go before progress is lost
CREATIVE_BLOCKS = tuple(
    block for block in BLOCK_IDS if block not in (AIR, BEDROCK))
# Break time per block comes from mine_frames() in blocks.py (it depends on
# the tool in your hand). All targets are ABSOLUTE world blocks (world X,
# world Y with Y up); the camera only decides whether the target is shown.


class Survival(Vitals):
    def __init__(self, difficulty=DIFFICULTY_NORMAL,
                 gamemode=GAMEMODE_SURVIVAL):
        self.inventory = Inventory()
        Vitals.__init__(self, difficulty, gamemode == GAMEMODE_CREATIVE)
        self.items = self.inventory.items
        self.counts = self.inventory.counts
        self.selected = 0
        self.aim_x = 1          # target block, relative to the player (in blocks)
        self.aim_y = 0          # positive = above the player
        self.job = None         # (mode, world_x, world_y) being worked on
        self.drop_item = None
        self.progress = 0
        self.idle = 0
        self.last_key = None
        self.changed = None     # (world_x, world_y) edited this frame
        self.redraw = False     # something moved (falling sand): full redraw
        self.hud_dirty = True
        if self.creative:
            for index in range(HOTBAR_SLOTS):
                self.items[index] = CREATIVE_BLOCKS[index]
                self.counts[index] = 64

    def target(self, player, section_x):
        # (world X, world Y) of the aimed block.
        col = (player.x + PLAYER_WIDTH // 2) // TILE + self.aim_x
        wy = (player.y + PLAYER_HEIGHT // 2) // TILE + self.aim_y
        return world.base(section_x) + col, wy

    def _visible(self, world_x, wy, section_x, cam_row):
        col = world_x - world.base(section_x)
        row = cam_row - wy
        ok = (col >= 0 and col < COLS and row >= HUD_ROWS
              and row < ROWS - HUD_BOTTOM_ROWS
              and wy >= 0 and wy < WORLD_H)
        return ok, col, row

    def cursor(self, player, section_x, cam_row):
        # (screen column, screen row, crack stage 0..8), or None if the
        # target is off screen or under the HUD.
        world_x, wy = self.target(player, section_x)
        ok, col, row = self._visible(world_x, wy, section_x, cam_row)
        if not ok:
            return None
        stage = 0
        job = self.job
        if job is not None and job[0] == 1 and job[1] == world_x and job[2] == wy:
            need = mine_frames(world.block_at(world_x, wy),
                               self.items[self.selected])
            if need:
                stage = self.progress * 8 // need
        return (col, row, stage)

    def update(self, key, player, section_x, cam_row):
        self.changed = None
        self.redraw = False
        fresh = key != self.last_key
        self.last_key = key
        if fresh:
            if key == KEY_LEFT:
                self._aim(-1, 0)
            elif key == KEY_RIGHT:
                self._aim(1, 0)
            elif key == KEY_UP:
                self._aim(0, 1)         # up on the screen = higher Y
            elif key == KEY_DOWN:
                self._aim(0, -1)
            elif key == KEY_PREV_ITEM:
                if self.creative:
                    self._cycle_creative_block(-1)
                else:
                    self.selected = (self.selected - 1) % HOTBAR_SLOTS
                    self.inventory.selected = self.selected
                    self.hud_dirty = True
            elif key == KEY_NEXT_ITEM:
                if self.creative:
                    self._cycle_creative_block(1)
                else:
                    self.selected = (self.selected + 1) % HOTBAR_SLOTS
                    self.inventory.selected = self.selected
                    self.hud_dirty = True

        if key == KEY_BREAK:
            self._work(1, player, section_x, cam_row)
        elif key == KEY_PLACE:
            self._work(2, player, section_x, cam_row)
        else:
            self.idle += 1
            if self.idle > GRACE:
                self.job = None
                self.progress = 0
        self.tick(key, player, section_x)

    def _cycle_creative_block(self, direction):
        current = self.items[self.selected]
        try:
            index = CREATIVE_BLOCKS.index(current)
        except ValueError:
            index = -1
        index = (index + direction) % len(CREATIVE_BLOCKS)
        self.items[self.selected] = CREATIVE_BLOCKS[index]
        self.counts[self.selected] = 64
        self.inventory.damages[self.selected] = 0
        self.hud_dirty = True

    def _aim(self, dx, dy):
        nx = self.aim_x + dx
        ny = self.aim_y + dy
        if nx * nx + ny * ny <= REACH_SQ:
            self.aim_x = nx
            self.aim_y = ny

    def _work(self, mode, player, section_x, cam_row):
        self.idle = 0
        world_x, wy = self.target(player, section_x)
        vis, col, _ = self._visible(world_x, wy, section_x, cam_row)
        block = world.block_at(world_x, wy)
        item = self.items[self.selected]
        bucket_action = None
        if mode == 2:
            bucket_action = survival_buckets.action(
                self, item, block, world_x, wy, col, player)
        food_value = FOOD.get(item, 0) if item is not None else 0
        planting = (mode == 2 and farming.is_plantable(item)
                    and block == FARMLAND)
        eat = mode == 2 and food_value > 0 and not planting
        need = 0
        ok = False
        if eat:                         # food is eaten anywhere
            need = EAT_FRAMES
            ok = (self.get_hunger() < MAX_HUNGER
                  and self.counts[self.selected] > 0)
            world_x = wy = -1
        elif vis:
            if mode == 1:
                if self.creative and block not in (AIR, BEDROCK):
                    need = 1
                elif is_crop(block):
                    need = PLACE_FRAMES
                else:
                    need = mine_frames(block, item if item is not None else -1)
                ok = need > 0
            elif bucket_action is not None:
                need = PLACE_FRAMES
                ok = True
            elif item is not None and tool_kind(item) == 4:
                need = PLACE_FRAMES
                ok = farming.can_till(world_x, wy, item)
            elif farming.is_plantable(item):
                need = PLACE_FRAMES
                ok = farming.can_plant(world_x, wy, self.inventory,
                                       self.selected)
            else:
                need = PLACE_FRAMES
                ok = (item is not None and item > AIR and is_block(item)
                      and (block == AIR or is_fluid(block))
                      and self.counts[self.selected] > 0
                      and self._supported(world_x, wy)
                      and not self._hits_player(col, wy, player))
        if not ok:
            self.job = None
            self.progress = 0
            return

        job = (mode, world_x, wy)
        if job != self.job:
            self.job = job
            self.progress = 0
        self.progress += 1
        if self.progress < need:
            return

        self.job = None
        self.progress = 0
        if eat:
            self.change_hunger(food_value)
            self._take()
            self.hud_dirty = True
            return
        if bucket_action is not None:
            survival_buckets.use(self, bucket_action, world_x, wy)
            return
        if mode == 1:
            survival_mining.break_block(
                self, block, world_x, wy, player, section_x)
            return
        elif item is not None and tool_kind(item) == 4:
            if not farming.till(world_x, wy, item):
                return
            self.damage_tool(self.selected)
            self.changed = (world_x, wy)
        elif farming.is_plantable(item):
            if not farming.plant(world_x, wy, self.inventory,
                                 self.selected):
                return
            self.changed = (world_x, wy + 1)
        else:
            world.set_block(world_x, wy, item)
            self._take()
            if item == SAND:
                self._settle(world_x, wy, player, section_x)
        self.changed = (world_x, wy)
        self.hud_dirty = True

    def _take(self):
        if self.creative:
            return
        self.counts[self.selected] -= 1
        if self.counts[self.selected] <= 0:
            self.counts[self.selected] = 0
            self.items[self.selected] = None
            self.inventory.damages[self.selected] = 0

    def damage_tool(self, slot, amount=1):
        if self.creative:
            return False
        item = self.items[slot]
        if tool_kind(item) < 0:
            return False
        damage = self.inventory.damages[slot] + amount
        if damage >= tool_max_durability(item):
            self.items[slot] = None
            self.counts[slot] = 0
            self.inventory.damages[slot] = 0
        else:
            self.inventory.damages[slot] = damage
        self.hud_dirty = True
        return True

    def _settle(self, world_x, y, player, section_x):
        # Sand drops until it rests on something solid (or on the player).
        col = world_x - world.base(section_x)
        while world.block_at(world_x, y) == SAND:
            land = y
            while land > 0 and not is_solid(world.block_at(world_x, land - 1)):
                land -= 1
            while land < y and self._hits_player(col, land, player):
                land += 1
            if land == y:
                break
            world.set_block(world_x, y, AIR)
            world.set_block(world_x, land, SAND)
            self.redraw = True
            y += 1

    def _give(self, block, amount=1):
        result = self.inventory.give(block, amount)
        if result:
            self.hud_dirty = True
        return result

    def _supported(self, world_x, wy):
        # Like Minecraft: a block must be placed against another block.
        return (is_solid(world.block_at(world_x - 1, wy))
                or is_solid(world.block_at(world_x + 1, wy))
                or is_solid(world.block_at(world_x, wy + 1))
                or is_solid(world.block_at(world_x, wy - 1)))

    def _hits_player(self, col, wy, player):
        left = col * TILE
        bottom = wy * TILE
        p_left = player.x + HIT_LEFT
        return (left < p_left + HIT_WIDTH and left + TILE > p_left
                and bottom < player.y + PLAYER_HEIGHT and bottom + TILE > player.y)
