from game.game_session import GameSession

MENU = "MENU"
GAME = "GAME"


def main():
    from core.controls import read_key, KEY_HOME, KEY_EXIT, KEY_EXIT_ALT
    from app.menu import Menu, NEW_WORLD, LOAD_WORLD
    import world.world as world_module

    menu = Menu()
    state = MENU
    game = None
    home_latched = False
    menu.render()
    while True:
        key_code = read_key()
        if key_code == KEY_EXIT or key_code == KEY_EXIT_ALT:
            if game is not None and not game.save():
                menu.notice = "Save failed: " + game.save_error
                menu.render()
            return
        if key_code != KEY_HOME:
            home_latched = False
        if key_code == KEY_HOME and not home_latched:
            home_latched = True
            if state == GAME:
                if game is not None and not game.save():
                    menu.notice = "Save failed: " + game.save_error
                state = MENU
                menu.render()
                continue
            if state == MENU and game is not None:
                state = GAME
                game.apply_settings(
                    menu.settings_page.skin,
                    menu.settings_page.show_coordinates,
                    menu.settings_page.reduced_effects)
                game.render_current()
                continue
        if state == MENU:
            action = menu.update(key_code)
            if action == NEW_WORLD:
                game = None
                try:
                    game = GameSession(
                        menu.settings_page.skin,
                        show_coordinates=menu.settings_page.show_coordinates,
                        reduced_effects=menu.settings_page.reduced_effects,
                        difficulty=menu.world_creation.difficulty,
                        gamemode=menu.world_creation.gamemode,
                        world_type=menu.world_creation.world_type)
                except ValueError as error:
                    menu.notice = str(error) or "World creation failed"
                    menu.render()
                else:
                    state = GAME
            elif action == LOAD_WORLD:
                names = world_module.world_names()
                if not names:
                    menu.notice = "No valid saved world"
                    menu.render()
                else:
                    game = None
                    try:
                        game = GameSession(
                            menu.settings_page.skin,
                            show_coordinates=menu.settings_page.show_coordinates,
                            reduced_effects=menu.settings_page.reduced_effects,
                            world_name=names[-1])
                    except ValueError as error:
                        menu.notice = str(error) or "World load failed"
                        menu.render()
                    else:
                        state = GAME
        elif state == GAME:
            if game is None:
                raise RuntimeError("GAME state without an active session")
            game.update(key_code)


