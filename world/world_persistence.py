from core.blocks import AIR, block_code, block_id_from_code


WORLD_ROOT = "worlds"
WORLD_INDEX = WORLD_ROOT + "_index.txt"
CHUNK_WIDTH = 16
WORLD_HEIGHT = 96
BASE36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _read_world_index():
    handle = None
    try:
        handle = open(WORLD_INDEX, "r")
        if handle is None:
            return []
        text = handle.read()
    except OSError:
        return []
    finally:
        if handle is not None:
            try:
                handle.close()
            except OSError:
                pass
    names = []
    for name in text.split("\n"):
        if name and name not in names and "/" not in name and "\\" not in name:
            names.append(name)
    return names


def _world_prefix(name):
    return WORLD_ROOT + "_" + name


def _legacy_world_names():
    names = []
    number = 1
    while True:
        name = "world" + str(number)
        manager = ChunkManager()
        manager.world_name = name
        manager.world_dir = WORLD_ROOT + "/" + name
        manager.chunks_dir = manager.world_dir + "/chunks"
        manager.legacy_layout = True
        if manager.load_info() is None:
            break
        names.append(name)
        number += 1
    return names


def _world_name_number():
    names = _read_world_index()
    for name in _legacy_world_names():
        if name not in names:
            names.append(name)
    used = []
    for name in names:
        if name.startswith("world"):
            try:
                number = int(name[5:])
            except ValueError:
                continue
            if number not in used:
                used.append(number)
    number = 1
    while number in used:
        number += 1
    return "world" + str(number)


def _world_sort_key(name):
    if name.startswith("world"):
        try:
            return int(name[5:])
        except ValueError:
            pass
    return 1000000


def chunk_filename(cx, cz):
    return "C" + str(cx) + "_" + str(cz) + ".txt"


def chunk_coordinates(world_x, world_z=0):
    return (world_x // CHUNK_WIDTH,
            world_z // CHUNK_WIDTH)


def chunk_world_x0(chunk_x):
    return chunk_x * CHUNK_WIDTH


class ChunkManager:
    def __init__(self):
        self.world_name = None
        self.world_dir = None
        self.chunks_dir = None
        self.legacy_layout = False
        self.loaded = {}
        self.modified = set()
        self.generated = set()
        self.generation_seed = None
        self.error = ""

    def create(self, name=None, spawn_x=192, spawn_y=66, spawn_z=0,
               generation_seed=None):
        self.error = ""
        if name is None:
            name = _world_name_number()
        if generation_seed is None:
            import core.noise as noise
            generation_seed = noise.SEED
        if (not isinstance(generation_seed, int)
                or isinstance(generation_seed, bool)
                or generation_seed < 0 or generation_seed > 65535):
            import core.noise as noise
            generation_seed = noise.SEED
            if (not isinstance(generation_seed, int)
                    or isinstance(generation_seed, bool)
                    or generation_seed < 0 or generation_seed > 65535):
                generation_seed = 37
        if (not name or "/" in name or "\\" in name
                or "\n" in name or "\r" in name):
            self.error = "invalid world name"
            return None
        world_dir = _world_prefix(name)
        chunks_dir = world_dir
        self.world_name = name
        self.world_dir = world_dir
        self.chunks_dir = chunks_dir
        self.legacy_layout = False
        self.loaded = {}
        self.modified = set()
        self.generated = set()
        self.generation_seed = generation_seed
        spawn_chunk_x = spawn_x // CHUNK_WIDTH
        spawn_chunk_z = spawn_z // CHUNK_WIDTH
        if not self.save_info(name, spawn_x, spawn_y, spawn_z,
                              spawn_chunk_x, spawn_chunk_z,
                              generation_seed=generation_seed):
            self.error = "cannot write/verify " + world_dir + "_info.txt"
            return None
        names = _read_world_index()
        if name not in names:
            names.append(name)
        if not self._safe_write(WORLD_INDEX, "\n".join(names) + "\n"):
            self.error = "cannot write/verify " + WORLD_INDEX
            return None
        return world_dir

    def open(self, name):
        self.error = ""
        if (not name or "/" in name or "\\" in name
                or "\n" in name or "\r" in name):
            self.error = "invalid world name"
            return None
        world_dir = _world_prefix(name)
        chunks_dir = world_dir
        self.world_name = name
        self.world_dir = world_dir
        self.chunks_dir = chunks_dir
        self.legacy_layout = False
        self.loaded = {}
        self.modified = set()
        self.generated = set()
        self.generation_seed = None
        info = self.load_info()
        if info is None:
            self.world_dir = WORLD_ROOT + "/" + name
            self.chunks_dir = self.world_dir + "/chunks"
            self.legacy_layout = True
            info = self.load_info()
        if info is None:
            self.error = "missing/invalid " + world_dir + "_info.txt"
        else:
            self.generation_seed = info.get("generation_seed")
        return info

    def save_info(self, name, player_x, player_y, player_z,
                  chunk_x, chunk_z, spawn_x=None, spawn_y=None, spawn_z=None,
                  generation_seed=None):
        if spawn_x is None:
            spawn_x = player_x
        if spawn_y is None:
            spawn_y = player_y
        if spawn_z is None:
            spawn_z = player_z
        if (generation_seed is None
                or not isinstance(generation_seed, int)
                or isinstance(generation_seed, bool)
                or generation_seed < 0 or generation_seed > 65535):
            import core.noise as noise
            generation_seed = noise.SEED
        text = (
            "world_name=" + name + "\n"
            "player_x=" + str(player_x) + "\n"
            "player_y=" + str(player_y) + "\n"
            "player_z=" + str(player_z) + "\n"
            "chunk_x=" + str(chunk_x) + "\n"
            "chunk_z=" + str(chunk_z) + "\n"
            "spawn_x=" + str(spawn_x) + "\n"
            "spawn_y=" + str(spawn_y) + "\n"
            "spawn_z=" + str(spawn_z) + "\n"
            "generation_seed=" + str(generation_seed) + "\n"
        )
        if self.legacy_layout:
            path = self.world_dir + "/world_info.txt"
        else:
            path = self.world_dir + "_info.txt"
        return self._safe_write(path, text)

    def load_info(self):
        result = {}
        if self.world_dir is None:
            return None
        handle = None
        try:
            if self.legacy_layout:
                path = self.world_dir + "/world_info.txt"
            else:
                path = self.world_dir + "_info.txt"
            handle = open(path, "r")
            if handle is None:
                return None
            text = handle.read()
            for line in text.split("\n"):
                if "=" in line:
                    key, value = line.split("=", 1)
                    result[key.strip()] = value.strip()
        except (OSError, ValueError):
            return None
        finally:
            if handle is not None:
                try:
                    handle.close()
                except OSError:
                    pass
        if result.get("world_name") != self.world_name:
            return None
        try:
            result["player_x"] = int(result["player_x"])
            result["player_y"] = int(result["player_y"])
            result["player_z"] = int(result["player_z"])
            result["chunk_x"] = int(result["chunk_x"])
            result["chunk_z"] = int(result["chunk_z"])
            result["spawn_x"] = int(result["spawn_x"])
            result["spawn_y"] = int(result["spawn_y"])
            result["spawn_z"] = int(result["spawn_z"])
            seed_text = result.get("generation_seed")
            if seed_text is None:
                result["generation_seed"] = None
            else:
                seed = int(seed_text)
                if seed < 0 or seed > 65535:
                    result["generation_seed"] = None
                else:
                    result["generation_seed"] = seed
        except (KeyError, ValueError):
            return None
        return result

    def world_names(self):
        names = _read_world_index()
        for name in _legacy_world_names():
            if name not in names:
                names.append(name)
        result = []
        for name in names:
            manager = ChunkManager()
            manager.world_name = name
            manager.world_dir = _world_prefix(name)
            if manager.load_info() is None:
                manager.world_dir = WORLD_ROOT + "/" + name
                manager.chunks_dir = manager.world_dir + "/chunks"
                manager.legacy_layout = True
            if manager.load_info() is not None:
                result.append(name)
        return tuple(sorted(result, key=_world_sort_key))

    def last_world_name(self):
        names = self.world_names()
        if names:
            return names[-1]
        return None

    def is_loaded(self, cx, cz=0):
        return (cx, cz) in self.loaded

    def load_chunk(self, cx, cz, generator):
        key = (cx, cz)
        if key in self.loaded:
            return self.loaded[key]
        if self.legacy_layout:
            path = self.chunks_dir + "/" + chunk_filename(cx, cz)
        else:
            path = self.chunks_dir + "_" + chunk_filename(cx, cz)
        columns = self._read_chunk(path)
        if columns is not None:
            self.loaded[key] = columns
            return columns
        columns = generator(cx)
        if columns is None:
            columns = [[AIR] * WORLD_HEIGHT for _ in range(CHUNK_WIDTH)]
        self.loaded[key] = columns
        self.generated.add(key)
        return columns

    def unload_chunk(self, cx, cz):
        key = (cx, cz)
        if key not in self.loaded:
            return True
        if key in self.modified:
            if not self.save_chunk(cx, cz):
                return False
        del self.loaded[key]
        self.modified.discard(key)
        return True

    def mark_modified(self, cx, cz=0):
        self.modified.add((cx, cz))

    def consume_generated(self, cx, cz=0):
        key = (cx, cz)
        if key not in self.generated:
            return False
        self.generated.discard(key)
        return True

    def save_chunk(self, cx, cz):
        key = (cx, cz)
        columns = self.loaded.get(key)
        if columns is None:
            return True
        lines = []
        try:
            for local_x in range(CHUNK_WIDTH):
                line = []
                column = columns[local_x]
                for y in range(WORLD_HEIGHT):
                    if y < len(column):
                        line.append(block_code(column[y]))
                    else:
                        line.append("00")
                lines.append("".join(line))
        except (IndexError, TypeError, KeyError):
            return False
        if self.legacy_layout:
            path = self.chunks_dir + "/" + chunk_filename(cx, cz)
        else:
            path = self.chunks_dir + "_" + chunk_filename(cx, cz)
        if not self._safe_write(path, "\n".join(lines) + "\n"):
            return False
        self.modified.discard(key)
        return True

    def save_modified(self):
        ok = True
        for key in tuple(self.modified):
            if not self.save_chunk(key[0], key[1]):
                ok = False
        return ok

    def save_all(self):
        ok = True
        for cx, cz in tuple(self.loaded):
            if not self.save_chunk(cx, cz):
                ok = False
        return ok

    def _read_chunk(self, path):
        handle = None
        text = ""
        try:
            handle = open(path, "r")
            if handle is None:
                return None
            text = handle.read(CHUNK_WIDTH * WORLD_HEIGHT * 2 + 256)
        except (OSError, ValueError):
            return None
        finally:
            if handle is not None:
                try:
                    handle.close()
                except OSError:
                    pass
        lines = text.split("\n")
        while lines and lines[-1] == "":
            lines.pop()
        if len(lines) != CHUNK_WIDTH:
            return None
        columns = []
        for line in lines:
            if len(line) != WORLD_HEIGHT * 2:
                return None
            column = []
            valid = True
            for index in range(0, len(line), 2):
                code = line[index:index + 2].upper()
                if (len(code) != 2 or code[0] not in BASE36
                        or code[1] not in BASE36):
                    valid = False
                    break
                block = block_id_from_code(code)
                if block == AIR and code != "00":
                    valid = False
                    break
                column.append(block)
            if not valid:
                return None
            columns.append(column)
        return columns

    def _safe_write(self, path, text):
        handle = None
        write_ok = False
        try:
            handle = open(path, "w")
            if handle is not None:
                handle.write(text)
                write_ok = True
        except (OSError, ValueError):
            write_ok = False
        finally:
            if handle is not None:
                try:
                    handle.close()
                except (OSError, ValueError):
                    write_ok = False
        if not write_ok:
            return False
        verify_handle = None
        verify_ok = False
        try:
            verify_handle = open(path, "r")
            if verify_handle is not None:
                verify_ok = verify_handle.read() == text
        except (OSError, ValueError):
            verify_ok = False
        finally:
            if verify_handle is not None:
                try:
                    verify_handle.close()
                except (OSError, ValueError):
                    verify_ok = False
        return verify_ok
