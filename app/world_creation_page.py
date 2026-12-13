from casioplot import clear_screen, draw_string, set_pixel, show_screen
from background import main as menu_background
from core.controls import KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_EXE
from core.world_options import DIFFICULTY_NAMES, GAMEMODE_NAMES, WORLD_NAMES

WIDTH = 384
HEIGHT = 192
TEXT = (250, 248, 229)
INK = (35, 40, 35)
PANEL = (37, 51, 45)
ROW = (65, 92, 65)
HIGHLIGHT = (230, 187, 83)
EDGE = (255, 232, 153)
ACCENT = (127, 163, 98)


def _rect(x, y, width, height, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(WIDTH, x + width)
    y1 = min(HEIGHT, y + height)
    for py in range(y0, y1):
        for px in range(x0, x1):
            set_pixel(px, py, color)


def _centered(text, y, color):
    draw_string((WIDTH - len(text) * 6) // 2, y, text, color, "small")


class WorldCreationPage:
    def __init__(self):
        self.difficulty = 2
        self.gamemode = 0
        self.world_type = 0
        self.selected = 0

    def render(self):
        clear_screen()
        menu_background.draw(0, -1, present=False)
        _rect(8, 8, 368, 34, PANEL)
        _rect(8, 8, 4, 34, HIGHLIGHT)
        _centered("CREATE WORLD", 19, TEXT)
        options = (
            ("Difficulty", DIFFICULTY_NAMES[self.difficulty]),
            ("Game mode", GAMEMODE_NAMES[self.gamemode]),
            ("World type", WORLD_NAMES[self.world_type]),
        )
        for index in range(len(options)):
            y = 48 + index * 24
            selected = index == self.selected
            _rect(38, y, 308, 21, EDGE if selected else PANEL)
            _rect(40, y + 2, 304, 17,
                  HIGHLIGHT if selected else ROW)
            color = INK if selected else TEXT
            draw_string(50, y + 7, options[index][0], color, "small")
            value = options[index][1]
            value_text = "< " + value + " >" if selected else value
            value_x = 334 - len(value_text) * 6
            draw_string(value_x, y + 7, value_text, color, "small")

        for index, label in ((3, "CREATE WORLD"), (4, "BACK")):
            y = 123 + (index - 3) * 24
            selected = index == self.selected
            fill = HIGHLIGHT if selected else (
                ACCENT if index == 3 else PANEL)
            color = INK if selected else TEXT
            _rect(38, y, 308, 21, EDGE if selected else PANEL)
            _rect(40, y + 2, 304, 17, fill)
            _centered(label, y + 7, color)

        show_screen()

    def update(self, key):
        if key == KEY_UP:
            self.selected = (self.selected - 1) % 5
        elif key == KEY_DOWN:
            self.selected = (self.selected + 1) % 5
        elif key == KEY_LEFT or key == KEY_RIGHT or key == KEY_EXE:
            direction = -1 if key == KEY_LEFT else 1
            if self.selected == 0:
                self.difficulty = (self.difficulty + direction) % len(
                    DIFFICULTY_NAMES)
            elif self.selected == 1:
                self.gamemode = (self.gamemode + direction) % len(
                    GAMEMODE_NAMES)
            elif self.selected == 2:
                self.world_type = (self.world_type + direction) % len(
                    WORLD_NAMES)
            elif self.selected == 3 and key == KEY_EXE:
                return "start"
            elif self.selected == 4 and key == KEY_EXE:
                return "back"
        self.render()
        return None
