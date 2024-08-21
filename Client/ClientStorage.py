def hello():
    # Returns a message indicating that the ORAM (Oblivious RAM) server initialization has begun.
    return "[*] ORAM INFO: Hello, Server! |  PosMap &  Stash Initialization"


class PositionMap:
    def __init__(self):
        # Initializes an empty map to store the positions of blocks.
        self.map = {}

    def set_position(self, block_idx, rand_path):
        # Sets the position of a block identified by 'block_idx' to a random path 'rand_path'.
        self.map[block_idx] = rand_path

    def get_position(self, block_idx):
        # Retrieves the position of the block identified by 'block_idx'.
        return self.map.get(block_idx)

    def __str__(self):
        # Returns a string representation of the position map.
        return str(self.map)


class Stash:
    def __init__(self):
        # Initializes an empty stash (temporary storage) to hold blocks.
        self.stash = []

    def add_block(self, block):
        # Adds a block to the stash.
        self.stash.append(block)

    def remove_block(self, block):
        # Removes a block from the stash.
        self.stash.remove(block)

    def search_block(self, block_idx):
        # Searches for a block in the stash by its index 'block_idx'.
        # If found, the block is removed from the stash and returned.
        for block in self.stash:
            if block.idx == block_idx:
                self.stash.remove(block)
                return block
        # Returns None if the block is not found in the stash.
        return None

    def __str__(self):
        # Returns a string representation of all blocks in the stash.
        return str([block.__str__() for block in self.stash])
