def hello():
    return "[*] ORAM INFO: Hello, Server! | PosMap & Stash Initialization"


class PositionMap:
    def __init__(self):
        self.map = {}

    def set_position(self, block_idx, rand_path):
        self.map[block_idx] = rand_path

    def get_position(self, block_idx):
        return self.map.get(block_idx)

    def __str__(self):
        return str(self.map)


class Stash:
    def __init__(self):
        self.stash = []

    def add_block(self, block):
        self.stash.append(block)

    def remove_block(self, block):
        self.stash.remove(block)

    def search_block(self, block_idx):
        for block in self.stash:
            if block.idx == block_idx:
                self.stash.remove(block)
                return block
        return None

    def __str__(self):
        return str([block.__str__() for block in self.stash])
