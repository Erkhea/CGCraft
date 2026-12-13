from persistence.literal_parser import literal_eval

SETTINGS_FILE = "calccraft_settings.cfg"
VERSION = 1


def defaults():
    return 0, True, False


def load(skin_count):
    handle = None

    try:
        handle = open(SETTINGS_FILE, "r")

        if handle is None:
            return defaults(), ""

        text = handle.read(128)

    except OSError:
        return defaults(), "Settings unavailable"

    finally:
        if handle is not None:
            try:
                handle.close()
            except OSError:
                pass

    if len(text) > 128:
        return defaults(), "Invalid settings; defaults loaded"

    try:
        data = literal_eval(text)
    except (ValueError, SyntaxError):
        return defaults(), "Invalid settings; defaults loaded"

    if (not isinstance(data, tuple) or len(data) != 4
            or data[0] != VERSION
            or not isinstance(data[1], int)
            or isinstance(data[1], bool)
            or data[1] < 0 or data[1] >= skin_count
            or not isinstance(data[2], bool)
            or not isinstance(data[3], bool)):
        return defaults(), "Invalid settings; defaults loaded"

    return data[1:], ""


def save(skin, show_coordinates, reduced_effects):
    if (not isinstance(skin, int) or isinstance(skin, bool)
            or not isinstance(show_coordinates, bool)
            or not isinstance(reduced_effects, bool)):
        raise ValueError("Invalid user settings")
    handle = None
    success = False
    try:
        handle = open(SETTINGS_FILE, "w")
        if handle is not None:
            handle.write(repr((VERSION, skin, show_coordinates,
                               reduced_effects)))
            success = True
    except OSError:
        success = False
    finally:
        if handle is not None:
            try:
                handle.close()
            except OSError:
                success = False
    return success
