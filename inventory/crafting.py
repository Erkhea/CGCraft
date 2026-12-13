import inventory.recipes as recipes


class CraftingGrid:
    # Cells are stored row by row with `width` cells per row, which is the
    # same order the inventory screen uses for its grid slots.
    def __init__(self, width):
        self.width = width
        self.items = [None] * (width * width)
        self.counts = [0] * (width * width)
        self.damages = [0] * (width * width)
        self.dirty = True
        self.current = None

    def invalidate(self):
        self.dirty = True

    def refresh(self):
        if self.dirty:
            self.current = recipes.match(self.items, self.width, self.counts)
            self.dirty = False
        return self.current

    def craft(self, inventory):
        found = self.refresh()
        if found is None:
            return False, [], []
        recipe, ox, oy = found
        if not inventory.give(recipe.output, recipe.amount):
            return False, [], []

        changed = []
        for y in range(recipe.height):
            for x in range(recipe.width):
                if recipe.pattern[y][x] is None:
                    continue
                index = (oy + y) * self.width + ox + x
                quantity = 1
                if recipe.quantities is not None:
                    quantity = recipe.quantities[y][x]
                self.counts[index] -= quantity
                if self.counts[index] <= 0:
                    self.counts[index] = 0
                    self.items[index] = None
                    self.damages[index] = 0
                if index not in changed:
                    changed.append(index)
        self.invalidate()
        self.refresh()
        return True, changed, inventory.last_changed
