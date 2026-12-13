from casioplot import clear_screen, set_pixel, show_screen, draw_string
from background import main as menu_background
from core.controls import KEY_UP, KEY_DOWN, KEY_LEFT, KEY_EXE, read_key
from app.settings_page import SettingsPage
from app.world_creation_page import WorldCreationPage

NEW_WORLD = "new_world"
LOAD_WORLD = "load_world"

WIDTH = 384
HEIGHT = 192
BUTTON_WIDTH = 176
BUTTON_HEIGHT = 22
BUTTON_X = (WIDTH - BUTTON_WIDTH) // 2
BUTTON_Y = (79, 105, 131)
BUTTONS = ("New World", "Load World", "Settings")

TITLE = (255, 255, 255)
TITLE_SHADOW = (105, 74, 42)
BUTTON_EDGE = (35, 38, 34)
BUTTON_FILL = (65, 92, 65)
BUTTON_HIGHLIGHT = (127, 163, 98)
SELECTED_FILL = (230, 187, 83)
SELECTED_EDGE = (255, 232, 153)
TEXT_LIGHT = (250, 248, 229)
TEXT_DARK = (39, 43, 35)
PANEL = (37, 51, 45)

TITLE_FONT = {
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "a": ("00000", "01110", "00001", "01111", "10001", "10011", "01101"),
    "l": ("00100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "c": ("00000", "01111", "10000", "10000", "10000", "10001", "01110"),
    "r": ("00000", "10110", "11001", "10000", "10000", "10000", "10000"),
    "f": ("00110", "01001", "01000", "11100", "01000", "01000", "01000"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110")
}

def _rect(x, y, w, h, color):
    x0 = x
    y0 = y
    x1 = x + w
    y1 = y + h
    if x0 < 0:
        x0 = 0
    if y0 < 0:
        y0 = 0
    if x1 > WIDTH:
        x1 = WIDTH
    if y1 > HEIGHT:
        y1 = HEIGHT
    for py in range(y0, y1):
        for px in range(x0, x1):
            set_pixel(px, py, color)


def _bitmap_text(text, y, scale, color, shadow=None):
    width = (len(text) * 5 + len(text) - 1) * scale
    x0 = (WIDTH - width) // 2
    for layer in range(2 if shadow is not None else 1):
        if shadow is not None and layer == 0:
            ink = shadow
            offset = 2
        else:
            ink = color
            offset = 0
        x = x0
        for char in text:
            glyph = TITLE_FONT[char]
            for row in range(7):
                line = glyph[row]
                for col in range(5):
                    if line[col] == "1":
                        _rect(x + col * scale + offset,
                              y + row * scale + offset,
                              scale, scale, ink)
            x += 6 * scale


def _draw_title():
    _bitmap_text("CGCraft", 38, 4, TITLE, TITLE_SHADOW)


def _draw_button(label, y, selected):
    fill = SELECTED_FILL if selected else BUTTON_FILL
    edge = SELECTED_EDGE if selected else BUTTON_EDGE
    text = TEXT_DARK if selected else TEXT_LIGHT
    _rect(BUTTON_X, y, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_EDGE)
    _rect(BUTTON_X + 1, y + 1, BUTTON_WIDTH - 2, BUTTON_HEIGHT - 2, fill)
    _rect(BUTTON_X + 2, y + 2, BUTTON_WIDTH - 4, 2,
          SELECTED_EDGE if selected else BUTTON_HIGHLIGHT)
    _rect(BUTTON_X + 1, y + BUTTON_HEIGHT - 2, BUTTON_WIDTH - 2, 1, edge)
    if selected:
        for row in range(7):
            _rect(BUTTON_X + 8 + row // 2, y + 7 + row, 2, 1, TEXT_DARK)
    text_x = (WIDTH - len(label) * 6) // 2
    draw_string(text_x, y + 7, label, text, "small")


def _centered_text(text, y, color):
    draw_string((WIDTH - len(text) * 6) // 2, y, text, color, "small")


def _notice_lines(notice):
    text = str(notice).strip()
    if not text:
        return ("World operation failed",)
    lines = []
    while text and len(lines) < 2:
        if len(text) <= 50:
            lines.append(text)
            text = ""
        else:
            split_at = text.rfind(" ", 0, 51)
            if split_at <= 0:
                split_at = 50
            lines.append(text[:split_at])
            text = text[split_at:].strip()
    if text:
        lines[-1] = lines[-1][:47] + "..."
    return tuple(lines)


def _draw_notice(notice):
    _rect(35, 155, 314, 22, BUTTON_EDGE)
    _rect(37, 157, 310, 18, PANEL)
    lines = _notice_lines(notice)
    for row in range(len(lines)):
        _centered_text(lines[row], 158 + row * 9, TEXT_LIGHT)


def _draw_main(selected, notice):
    clear_screen()
    menu_background.draw(0, -1, present=False)
    _draw_title()
    for i in range(len(BUTTONS)):
        _draw_button(BUTTONS[i], BUTTON_Y[i], i == selected)
    if notice:
        _draw_notice(notice)


class Menu:
    def __init__(self):
        self.selected = 0
        self.settings = False
        self.settings_page = SettingsPage()
        self.create_world = False
        self.world_creation = WorldCreationPage()
        self.notice = self.settings_page.notice or False
        self.confirm_new = False
        self.last_key = None

    def render(self):
        _draw_main(self.selected, self.notice)
        show_screen()

    def _open_world_creation(self):
        self.create_world = True
        self.world_creation.render()

    def update(self, key):
        if key == self.last_key:
            return None
        self.last_key = key

        if self.confirm_new:
            if key == KEY_EXE:
                self.confirm_new = False
                self.notice = False
                self._open_world_creation()
            if key == KEY_LEFT:
                self.confirm_new = False
                self.notice = False
                self.render()
            return None
        if self.create_world:
            action = self.world_creation.update(key)
            if action == "start":
                self.create_world = False
                return NEW_WORLD
            if action == "back":
                self.create_world = False
                self.render()
            return None
        if self.settings:
            if self.settings_page.update(key):
                self.settings = False
                self.notice = False
                self.render()
            return None

        redraw = False
        if self.notice:
            self.notice = False
            self.render()

        if key == KEY_UP or key == KEY_DOWN:
            old = self.selected
            if key == KEY_UP:
                self.selected = (self.selected - 1) % len(BUTTONS)
            else:
                self.selected = (self.selected + 1) % len(BUTTONS)
            if self.selected != old:
                _draw_button(BUTTONS[old], BUTTON_Y[old], False)
                _draw_button(BUTTONS[self.selected],
                             BUTTON_Y[self.selected], True)
                redraw = True
        elif key == KEY_EXE:
            if self.selected == 0:
                self._open_world_creation()
                return None
            if self.selected == 1:
                return LOAD_WORLD
            else:
                self.settings = True
                self.settings_page.render()
            return None

        if redraw:
            show_screen()
        return None


def run_menu():
    menu = Menu()
    menu.render()
    while True:
        action = menu.update(read_key())
        if action == NEW_WORLD:
            return action
