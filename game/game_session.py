import world.world as world
import rendering.renderer as renderer
import rendering.hud as hud
import inventory.inventory_ui as inventory_ui
import game.game_session_render as game_session_render
from entities.player import Player, PLAYER_HEIGHT, PLAYER_WIDTH
from game.survival import Survival
from entities.camera import Camera
from core.controls import KEY_TOOLS, KEY_OK, KEY_EXE, KEY_NONE
from core.blocks import CRAFTING_TABLE, FURNACE, CHEST, NETHER_PORTAL, END_PORTAL
from core.blocks import SEEDS, CARROT, POTATO
from core.dimensions import OVERWORLD, NETHER, END
from entities.dropped_items import DroppedItemSystem
from core.world_options import (DIFFICULTY_HARD, DIFFICULTY_NORMAL,
                           DIFFICULTY_PEACEFUL, GAMEMODE_CREATIVE,
                           GAMEMODE_SURVIVAL, WORLD_DEFAULT, WORLD_SUPERFLAT)
import inventory.smelting as smelting
import world.fluid_simulation as fluid_simulation
import persistence.save_data as save_data

DAY_PHASE_TICKS = 12000


class GameSession:
    def __init__(self, skin_index, seed=None,
                 show_coordinates=True, reduced_effects=False,
                 difficulty=DIFFICULTY_NORMAL,
                 gamemode=GAMEMODE_SURVIVAL, world_type=WORLD_DEFAULT,
                 world_name=None):
        if (not isinstance(difficulty, int) or isinstance(difficulty, bool)
                or difficulty < DIFFICULTY_PEACEFUL
                or difficulty > DIFFICULTY_HARD):
            raise ValueError("Invalid difficulty")
        if (not isinstance(gamemode, int) or isinstance(gamemode, bool)
                or gamemode not in (GAMEMODE_SURVIVAL, GAMEMODE_CREATIVE)):
            raise ValueError("Invalid game mode")
        if (not isinstance(world_type, int) or isinstance(world_type, bool)
                or world_type not in (WORLD_DEFAULT, WORLD_SUPERFLAT)):
            raise ValueError("Invalid world type")
        self.world = world
        self.renderer = renderer
        self.hud = hud
        self.inventory_ui = inventory_ui
        self.crafting_table_id = CRAFTING_TABLE
        self.furnace_id = FURNACE
        self.interact_key = KEY_OK
        self.respawn_key = KEY_EXE
        self.skin_index = skin_index
        self.show_coordinates = show_coordinates
        self.reduced_effects = reduced_effects
        self.difficulty = difficulty
        self.gamemode = gamemode
        self.world_type = world_type
        self.world_options = (difficulty, gamemode, world_type)
        self.inventory_key = KEY_TOOLS
        self.player_height = PLAYER_HEIGHT
        renderer.set_reduced_effects(reduced_effects)
        world.reset(seed, world_type)
        loaded_world_info = None
        if world_name is not None:
            loaded_world_info = world.open_world(world_name)
            if loaded_world_info is None:
                raise ValueError("World load failed: "
                                 + (world.last_world_error()
                                    or "metadata unavailable"))
        else:
            created_world = world.create_world(
                spawn_x=world.COL_OFFSET * world.TILE_SIZE
                        + world.TILE_SIZE // 2 - 12,
                spawn_y=world.SPAWN_Y,
                spawn_z=0)
            if created_world is None:
                raise ValueError("World creation failed: "
                                 + (world.last_world_error()
                                    or "storage unavailable"))
        tile = world.TILE_SIZE
        self.section_x = 0
        self.spawn_x = (world.COL_OFFSET * tile + tile // 2
                        - PLAYER_WIDTH // 2)
        self.spawn_y = (world.SPAWN_Y + 2) * tile
        self.player = Player(
            self.spawn_x, self.spawn_y, gamemode == GAMEMODE_CREATIVE)
        if loaded_world_info is not None:
            world_x = loaded_world_info["player_x"]
            section_x = 0
            for candidate in range(-100, 101):
                left = world.base(candidate)
                if left <= world_x < left + world.SECTION_STEP:
                    section_x = candidate
                    break
            self.section_x = section_x
            world_x_in_section = world_x - world.base(section_x)
            self.player.x = (world_x_in_section * tile
                             + tile // 2 - PLAYER_WIDTH // 2)
            self.player.y = loaded_world_info["player_y"] * tile
        else:
            self.player.drop_to_ground(self.section_x)
        self.camera = Camera()
        self.survival = Survival(difficulty, gamemode)
        if loaded_world_info is None and gamemode == GAMEMODE_SURVIVAL:
            self.survival.inventory.give_many(
                ((SEEDS, 1), (CARROT, 1), (POTATO, 1)))
        self.drops = DroppedItemSystem()
        self.survival.drop_item = self.drops.drop_item
        self.day_ticks = 0
        self.death_drops_done = False
        self.skin_index = skin_index
        renderer.set_skin(skin_index)
        self.camera.snap(self.player)
        if loaded_world_info is not None:
            saved_state = save_data.load()
            if saved_state is not None:
                save_data.restore(self, saved_state)
                self.camera.snap(self.player)
        self.autosave_ticks = 0
        self.save_failed = False
        self.save_error = ""
        self.inventory_key_latched = False
        self.table_key_latched = False
        if self.survival.dead:
            self._drop_inventory_on_death()
            self.survival.inventory.is_open = False
            self.render_current()
        elif self.survival.inventory.is_open:
            inventory_ui.draw_inventory(
                self.survival.inventory, self.skin_index)
            renderer.show()
            self.cursor = None
        else:
            self.cursor = self.draw_all()
        self.coords = (self.player.block_x(self.section_x),
                       self.player.block_y())

    def apply_settings(self, skin_index, show_coordinates, reduced_effects):
        self.skin_index = skin_index
        self.show_coordinates = show_coordinates
        self.reduced_effects = reduced_effects
        self.renderer.set_skin(skin_index)
        self.renderer.set_reduced_effects(reduced_effects)

    def save(self):
        player_x = self.player.block_x(self.section_x)
        chunks_ok = world.save_world()
        player_ok = save_data.save(self)
        metadata_ok = world.save_world_metadata(
            player_x, self.player.block_y(), 0,
            player_x // world.CH, 0)
        self.save_failed = not (metadata_ok and chunks_ok and player_ok)
        if not chunks_ok:
            self.save_error = "chunks"
        elif not player_ok:
            self.save_error = "player state"
        elif not metadata_ok:
            self.save_error = "world metadata"
        else:
            self.save_error = ""
        self.autosave_ticks = 0
        return not self.save_failed

    def is_night(self):
        return (self.day_ticks // DAY_PHASE_TICKS) % 2 == 1

    def draw_all(self):
        return game_session_render.draw_all(self)

    def respawn(self):
        player = self.player
        player.flying = False
        self.survival.revive()
        self.death_drops_done = False
        inventory = self.survival.inventory
        inventory.is_open = False
        inventory.held_item = None
        inventory.held_count = 0
        inventory.held_damage = 0
        self.survival.job = None
        self.survival.progress = 0
        if world.dimension() != OVERWORLD:
            world.switch_dimension(OVERWORLD)
        self.section_x = 0
        player.x = self.spawn_x
        player.y = self.spawn_y
        player.fall_speed = 0
        player.fall_dist = 0
        player.landed = 0
        player.drop_to_ground(self.section_x)
        self.camera.snap(player)
        self.cursor = self.draw_all()
        self.coords = (player.block_x(self.section_x), player.block_y())

    def _drop_inventory_on_death(self):
        if self.death_drops_done or not self.survival.dead:
            return
        import game.game_death as game_death
        game_death.drop_inventory(self)
        self.death_drops_done = True

    def render_current(self):
        game_session_render.render_current(self)

    def update(self, key_code):
        self.autosave_ticks += 1
        self.day_ticks += 1
        if self.autosave_ticks >= 1800:
            self.save()
        player = self.player
        survival = self.survival
        inventory = survival.inventory
        furnace_changed = False
        player_block_x = player.block_x(self.section_x)
        crop_events = world.tick_crops()
        fluid_events = fluid_simulation.tick(player_block_x,
                                             player.block_y())
        for furnace in world.furnaces_near(
                player_block_x, world.SECTION_COLUMNS // 2):
            if smelting.tick(furnace[2]):
                furnace_changed = True
        if survival.dead:
            self._drop_inventory_on_death()
            if key_code == self.respawn_key:
                self.respawn()
            return
        if inventory.is_open:
            survival.update(KEY_NONE, player, self.section_x,
                            self.camera.row)
            if not survival.dead:
                self.drops.update(player, self.section_x, survival)
            if survival.dead:
                self._drop_inventory_on_death()
                inventory.is_open = False
                self.cursor = self.draw_all()
                hud.draw_death()
                renderer.show()
                return
            closed, changed, held_changed = inventory.handle_screen_key(key_code)
            if closed:
                if key_code == self.inventory_key:
                    self.inventory_key_latched = True
                self.cursor = self.draw_all()
            else:
                if changed:
                    inventory_ui.draw_changed_slots(inventory, changed)
                if held_changed:
                    inventory_ui.draw_carried(inventory)
                if furnace_changed and inventory.screen_mode == "furnace":
                    inventory_ui.draw_furnace_progress(inventory)
                if changed or held_changed or (
                        furnace_changed and inventory.screen_mode == "furnace"):
                    renderer.show()
            return
        if self.inventory_key_latched:
            if key_code == self.inventory_key:
                return
            self.inventory_key_latched = False
        if key_code == self.inventory_key:
            self.inventory_key_latched = True
            inventory.open_screen(key_code)
            player.last_key = self.inventory_key
            survival.last_key = self.inventory_key
            inventory_ui.draw_inventory(inventory, self.skin_index)
            renderer.show()
            return
        if self.table_key_latched:
            if key_code == self.interact_key:
                return
            self.table_key_latched = False
        if key_code == self.interact_key:
            target_x, target_y = survival.target(player, self.section_x)
            target_block = world.block_at(target_x, target_y)
            mode = None
            if target_block in (self.crafting_table_id, self.furnace_id,
                                CHEST):
                self.table_key_latched = True
                mode = "table"
                if target_block == self.furnace_id:
                    mode = "furnace"
                    inventory.furnace_pos = (target_x, target_y)
                elif target_block == CHEST:
                    mode = "chest"
                    inventory.chest_pos = (target_x, target_y)
            elif target_block in (NETHER_PORTAL, END_PORTAL):
                self.table_key_latched = True
                player.last_key = self.interact_key
                survival.last_key = self.interact_key
                destination = (NETHER if target_block == NETHER_PORTAL
                               else END)
                if world.dimension() == destination:
                    destination = OVERWORLD
                world.switch_dimension(destination)
                self.section_x = 0
                player.x = self.spawn_x
                portal_x = world.base(0) + world.COL_OFFSET
                surface = world.surface_at(portal_x)
                player.y = (surface + 2) * world.TILE_SIZE
                player.drop_to_ground(self.section_x)
                portal = (NETHER_PORTAL if destination == NETHER
                          else END_PORTAL if destination == END
                          else target_block)
                world.set_block(portal_x, surface + 1, portal)
                self.camera.snap(player)
                self.cursor = self.draw_all()
                self.coords = (player.block_x(self.section_x),
                               player.block_y())
                return
            if mode is not None:
                inventory.open_screen(key_code, mode)
                player.last_key = self.interact_key
                survival.last_key = self.interact_key
                inventory_ui.draw_inventory(inventory, self.skin_index)
                renderer.show()
                return
        old_x, old_y = player.x, player.y
        old_frame, old_section_x = player.frame, self.section_x
        self.section_x = player.update(key_code, self.section_x)
        survival.update(key_code, player, self.section_x, self.camera.row)
        drop_events = self.drops.update(player, self.section_x, survival)
        self._drop_inventory_on_death()
        game_session_render.render_frame(
            self, old_x, old_y, old_frame, old_section_x, crop_events,
            drop_events, fluid_events)
