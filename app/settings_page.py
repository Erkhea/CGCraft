from casioplot import clear_screen, draw_string, set_pixel, show_screen
from background import main as menu_background
from core.controls import KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_EXE
from rendering.skins import SKIN_NAMES, draw_preview
from persistence.user_settings import load, save

WIDTH = 384
HEIGHT = 192
TEXT = (250, 248, 229)
INK = (35, 40, 35)
PANEL = (37, 51, 45)
ROW = (65, 92, 65)
HIGHLIGHT = (230, 187, 83)
EDGE = (255, 232, 153)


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


class SettingsPage:
    def __init__(self):
        values, self.notice = load(len(SKIN_NAMES))
        self.skin, self.show_coordinates, self.reduced_effects = values
        self.selected = 0

    def _row(self, index, label, value, y):
        selected = index == self.selected
        fill = HIGHLIGHT if selected else ROW
        text = INK if selected else TEXT
        _rect(28, y, 328, 21, EDGE if selected else PANEL)
        _rect(30, y + 2, 324, 17, fill)
        if index == 0:
            draw_preview(self.skin, 40, y + 2, 1)
            draw_string(54, y + 7, label, text, "small")
        else:
            draw_string(42, y + 7, label, text, "small")
        value_text = "< " + value + " >" if selected else value
        value_x = 340 - len(value_text) * 6
        draw_string(value_x, y + 7, value_text, text, "small")

    def _draw_settings(self):
        clear_screen()
        menu_background.draw(0, -1, present=False)
        _rect(8, 8, 368, 34, PANEL)
        _rect(8, 8, 4, 34, HIGHLIGHT)
        _centered("SETTINGS", 19, TEXT)
        rows = (
            ("Skin", SKIN_NAMES[self.skin]),
            ("Coordinates", "ON" if self.show_coordinates else "OFF"),
            ("Night shading", "REDUCED" if self.reduced_effects else "FULL"),
            ("Back", "RETURN"),
        )
        for index in range(len(rows)):
            self._row(index, rows[index][0], rows[index][1],
                      46 + index * 23)

    def render(self):
        self._draw_settings()
        show_screen()

    def _save(self):
        if save(self.skin, self.show_coordinates, self.reduced_effects):
            self.notice = ""
        else:
            self.notice = "Settings not saved"

    def update(self, key):
        if key == KEY_UP:
            self.selected = (self.selected - 1) % 4
        elif key == KEY_DOWN:
            self.selected = (self.selected + 1) % 4
        elif key == KEY_LEFT or key == KEY_RIGHT or key == KEY_EXE:
            direction = -1 if key == KEY_LEFT else 1
            if self.selected == 0:
                self.skin = (self.skin + direction) % len(SKIN_NAMES)
                self._save()
            elif self.selected == 1:
                self.show_coordinates = not self.show_coordinates
                self._save()
            elif self.selected == 2:
                self.reduced_effects = not self.reduced_effects
                self._save()
            elif self.selected == 3 and key == KEY_EXE:
                return True
        self.render()
        return False
