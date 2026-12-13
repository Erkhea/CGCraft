from casioplot import getkey

KEY_NONE = 0
KEY_UP = 14
KEY_DOWN = 34
KEY_EXE = 95
KEY_OK = 24
KEY_LEFT = 23
KEY_RIGHT = 25
KEY_HOME = 12
KEY_EXIT = 16
KEY_EXIT_ALT = 26
KEY_TOOLS = 35          # existing catalog key opens the inventory
KEY_JUMP = 62          # 8
KEY_MOVE_LEFT = 71     # 4
KEY_MOVE_RIGHT = 73    # 6
KEY_SPRINT = 81        # 1
KEY_SNEAK = 83         # 3

# User-verified interaction keys.
KEY_BREAK = 72          # 5
KEY_PLACE = 82           # 2
KEY_PREV_ITEM = 61       # 7
KEY_NEXT_ITEM = 63       # 9


def read_key():
    return getkey()
