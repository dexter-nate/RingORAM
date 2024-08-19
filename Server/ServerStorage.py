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
    def __init__(self, randomness, bucket_index):
        self.randomness = randomness
        self.bucket_index = bucket_index
        self.count = 0
        self.current_real_blocks = 0
        self.dummies_pos = list(range(BUCKET_SIZE))
        self.real_pos = {}
        self.leaves = self.get_leaves()
        self.blocks = [Block(-1, 0, True, -1) for _ in range(BUCKET_SIZE)]

    def get_leaves(self):
        if self.bucket_index == 0:
            # Root node, return all leaves
            return list(range(LEAVES_OFFSET, LEAVES_OFFSET + LEAVES_NUMBER))
        elif LEAVES_OFFSET <= self.bucket_index < LEAVES_OFFSET + LEAVES_NUMBER:
            # Leaf node
            return [self.bucket_index]
        else:
            # Intermediate node
            leaves = []
            nodes = [self.bucket_index]
            while nodes:
                node = nodes.pop(0)
                left_child = 2 * node + 1
                right_child = 2 * node + 2

                if LEAVES_OFFSET <= left_child <= LEAVES_OFFSET + LEAVES_NUMBER:
                    leaves.append(left_child)
                elif left_child < LEAVES_OFFSET:
                    nodes.append(left_child)

                if LEAVES_OFFSET <= right_child <= LEAVES_OFFSET + LEAVES_NUMBER:
                    leaves.append(right_child)
                elif right_child < LEAVES_OFFSET:
                    nodes.append(right_child)

            return leaves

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
        leaves_str = ", ".join(str(leaf) for leaf in self.leaves)
        return (f"Idx: {self.bucket_index}, Count: {self.count}, Current RB: {self.current_real_blocks}, "
                f"Real Positions: {self.real_pos}, Dummy Positions: {self.dummies_pos}, "
                f"Leaves: [{leaves_str}]\n\tBlocks:\n\t\t{block_str}")
