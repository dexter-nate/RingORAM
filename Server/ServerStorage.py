from Config import *


def hello():
    return "[*] ORAM INFO: Hello, Client! | Buckets & Blocks Initialization"


class Block:
    def __init__(self, idx, data, valid, path):
        self.idx = idx
        self.data = data
        self.valid = valid
        self.path = path

    def invalidate(self):
        self.valid = False

    def validate(self):
        self.valid = True

    def set_data(self, new_data):
        self.data = new_data

    def set_path(self, new_path):
        self.path = new_path

    def __str__(self):
        return f"Idx: {self.idx}, Data: {self.data}, Valid: {self.valid}, Path: {self.path}"


class Bucket:
    def __init__(self, randomness):
        self.randomness = randomness
        self.count = 0
        self.current_real_blocks = 0
        self.dummies_pos = list(range(BUCKET_SIZE))
        self.real_pos = {}
        self.blocks = [Block(-1, 0, True, -1) for _ in range(BUCKET_SIZE)]

    def get_block_offset(self, block_idx):
        if block_idx in self.real_pos.keys():
            offset_real_block = self.real_pos.pop(block_idx)
            return offset_real_block
        else:
            offset_dummy_block = self.randomness.get_rand(self.dummies_pos, element=True)
            self.dummies_pos.remove(offset_dummy_block)
            return offset_dummy_block

    def reset_dummies_pos(self):
        self.dummies_pos = list(range(BUCKET_SIZE))

    def valid_all_block(self):
        for block in self.blocks:
            block.validate()

    def __str__(self):
        block_str = "\n\t\t".join(block.__str__() for block in self.blocks)
        return f"Count: {self.count}, Current Real Blocks: {self.current_real_blocks}, Real Positions: {self.real_pos}, Dummy Positions: {self.dummies_pos}\n\tBlocks:\n\t\t{block_str}"
