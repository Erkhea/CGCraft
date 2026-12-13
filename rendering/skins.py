from casioplot import set_pixel

SKIN_NAMES = ("Steve", "Alex", "Miner")
SKIN_COUNT = 3

# 8x16 front view, shared by every skin; letters are looked up in the
# skin's palette. W = eye white, E = iris, N = nose, M = mouth, C = shirt,
# c = sleeve, S = skin, P/p = trousers, G/g = shoes.
UPPER = (".HHHHHH.", ".HHHHHH.", ".HSSSSH.", ".WESSEW.",
         ".SSNNSS.", ".SMMMMS.", "cCCCCCCc", "cCCCCCCc",
         "SCCCCCCS", "SCCCCCCS", ".CCCCCC.")
STAND_LEGS = (".PPppPP.", ".PPppPP.", ".PPppPP.", ".PPppPP.", ".GGggGG.")
WALK_LEGS = (".PPPPPP.", ".PP..PP.", ".PP..PP.", ".PP..PP.", ".GG..GG.")


def _dk(c):
    return (c[0] * 3 // 4, c[1] * 3 // 4, c[2] * 3 // 4)


def _pal(hair, skin, iris, nose, mouth, shirt, sleeve, pants, shoe):
    return {"H": hair, "S": skin, "W": (238, 238, 238), "E": iris,
            "N": nose, "M": mouth, "C": shirt, "c": sleeve, "P": pants,
            "p": _dk(pants), "G": shoe, "g": _dk(shoe)}


SKIN_COLORS = (
    _pal((67, 45, 25), (201, 145, 108), (61, 47, 145), (160, 102, 72),
         (122, 72, 52), (0, 170, 170), (0, 148, 150), (50, 52, 140),
         (110, 110, 112)),
    _pal((214, 126, 48), (226, 170, 130), (40, 120, 60), (190, 130, 95),
         (150, 88, 66), (92, 168, 62), (74, 142, 50), (92, 66, 44),
         (70, 70, 72)),
    _pal((240, 196, 36), (201, 145, 108), (61, 47, 145), (160, 102, 72),
         (122, 72, 52), (196, 98, 38), (160, 78, 30), (60, 60, 70),
         (40, 40, 44))
)


def skin_rows(index, frame=0):
    if (not isinstance(frame, int) or isinstance(frame, bool)
            or frame not in (0, 1)):
        frame = 0
    if frame:
        return UPPER + WALK_LEGS
    return UPPER + STAND_LEGS


def draw_preview(index, x, y, scale):
    if (not isinstance(index, int) or isinstance(index, bool)
            or index < 0 or index >= SKIN_COUNT):
        index = 0
    rows = skin_rows(index)
    colors = SKIN_COLORS[index]
    for row in range(len(rows)):
        for col in range(8):
            symbol = rows[row][col]
            if symbol == ".":
                continue
            color = colors[symbol]
            for dy in range(scale):
                for dx in range(scale):
                    set_pixel(x + col * scale + dx,
                              y + row * scale + dy, color)
